from celery import current_task
from app import celery, db, logger
from app.models import Run, RunLog, Workflow
from app.executors import get_executor
from datetime import datetime
import traceback
import uuid

@celery.task(bind=True)
def execute_workflow_task(self, run_id):
    """Execute a workflow run"""
    try:
        logger.info("Starting workflow execution", run_id=run_id, task_id=self.request.id)
        
        # Get run and workflow
        run = Run.query.get(run_id)
        if not run:
            raise ValueError(f"Run {run_id} not found")
        
        workflow = Workflow.query.get(run.workflow_id)
        if not workflow:
            raise ValueError(f"Workflow {run.workflow_id} not found")
        
        # Update run status
        run.status = 'running'
        db.session.commit()
        
        # Execute the workflow
        executor = WorkflowExecutor(run, workflow)
        success = executor.execute()
        
        # Update final status
        run.status = 'completed' if success else 'failed'
        run.finished_at = datetime.utcnow()
        db.session.commit()
        
        logger.info("Workflow execution completed", 
                   run_id=run_id, 
                   status=run.status, 
                   duration=run.get_duration())
        
        return {
            'run_id': run_id,
            'status': run.status,
            'duration': run.get_duration()
        }
        
    except Exception as e:
        logger.error("Workflow execution failed", 
                    run_id=run_id, 
                    error=str(e), 
                    traceback=traceback.format_exc())
        
        # Update run status to failed
        try:
            run = Run.query.get(run_id)
            if run:
                run.status = 'failed'
                run.error_message = str(e)
                run.finished_at = datetime.utcnow()
                db.session.commit()
        except:
            pass
        
        raise

class WorkflowExecutor:
    """Main workflow execution engine"""
    
    def __init__(self, run, workflow):
        self.run = run
        self.workflow = workflow
        self.nodes = {node['id']: node for node in workflow.get_nodes()}
        self.edges = workflow.get_edges()
        self.node_outputs = {}  # Store outputs from executed nodes
        self.execution_order = []
        
    def execute(self):
        """Execute the workflow"""
        try:
            # Build execution plan
            execution_plan = self._build_execution_plan()
            logger.info("Built execution plan", 
                       run_id=self.run.id, 
                       plan_length=len(execution_plan))
            
            # Execute nodes in order
            for node_id in execution_plan:
                if not self._execute_node(node_id):
                    logger.error("Node execution failed, stopping workflow", 
                               run_id=self.run.id, 
                               node_id=node_id)
                    return False
            
            return True
            
        except Exception as e:
            logger.error("Workflow execution error", 
                        run_id=self.run.id, 
                        error=str(e))
            return False
    
    def _build_execution_plan(self):
        """Build topological order of nodes for execution"""
        # Find nodes with no incoming edges (start nodes)
        incoming_edges = {}
        for edge in self.edges:
            target = edge['target']
            if target not in incoming_edges:
                incoming_edges[target] = []
            incoming_edges[target].append(edge['source'])
        
        # Start with nodes that have no incoming edges
        start_nodes = [node_id for node_id in self.nodes.keys() 
                      if node_id not in incoming_edges]
        
        # Topological sort
        execution_order = []
        visited = set()
        temp_visited = set()
        
        def visit(node_id):
            if node_id in temp_visited:
                raise ValueError("Cycle detected in workflow")
            if node_id in visited:
                return
            
            temp_visited.add(node_id)
            
            # Visit all nodes that depend on this one
            for edge in self.edges:
                if edge['source'] == node_id:
                    visit(edge['target'])
            
            temp_visited.remove(node_id)
            visited.add(node_id)
            execution_order.append(node_id)
        
        # Visit all nodes
        for node_id in self.nodes.keys():
            if node_id not in visited:
                visit(node_id)
        
        # Reverse to get correct execution order
        execution_order.reverse()
        return execution_order
    
    def _execute_node(self, node_id):
        """Execute a single node"""
        node = self.nodes[node_id]
        node_type = node.get('type')
        
        # Create run log entry
        run_log = RunLog(
            run_id=self.run.id,
            node_id=node_id,
            node_type=node_type,
            status='running'
        )
        db.session.add(run_log)
        db.session.commit()
        
        try:
            logger.info("Executing node", 
                       run_id=self.run.id, 
                       node_id=node_id, 
                       node_type=node_type)
            
            # Prepare inputs from connected nodes
            inputs = self._prepare_node_inputs(node_id)
            run_log.input_json = inputs
            
            # Get executor for this node type
            executor = get_executor(node_type)
            if not executor:
                raise ValueError(f"No executor found for node type: {node_type}")
            
            # Execute the node
            result = executor.execute(
                node_config=node.get('data', {}),
                inputs=inputs,
                run_context={
                    'run_id': self.run.id,
                    'workflow_id': self.workflow.id,
                    'organization_id': self.workflow.organization_id,
                    'correlation_id': self.run.correlation_id
                }
            )
            
            # Store outputs
            self.node_outputs[node_id] = result.get('output', {})
            run_log.output_json = result.get('output', {})
            run_log.execution_metadata = result.get('metadata', {})
            run_log.status = 'completed'
            run_log.finished_at = datetime.utcnow()
            
            logger.info("Node execution completed", 
                       run_id=self.run.id, 
                       node_id=node_id,
                       duration=run_log.get_duration())
            
        except Exception as e:
            error_msg = str(e)
            logger.error("Node execution failed", 
                        run_id=self.run.id, 
                        node_id=node_id, 
                        error=error_msg,
                        traceback=traceback.format_exc())
            
            run_log.status = 'failed'
            run_log.error_message = error_msg
            run_log.finished_at = datetime.utcnow()
            
            db.session.commit()
            return False
        
        db.session.commit()
        return True
    
    def _prepare_node_inputs(self, node_id):
        """Prepare inputs for a node from connected upstream nodes"""
        inputs = {}
        
        # Find all edges that connect to this node
        for edge in self.edges:
            if edge['target'] == node_id:
                source_node_id = edge['source']
                source_output_key = edge.get('sourceHandle', 'output')
                target_input_key = edge.get('targetHandle', 'input')
                
                # Get output from source node
                if source_node_id in self.node_outputs:
                    source_output = self.node_outputs[source_node_id]
                    
                    # Map specific output key to input key
                    if isinstance(source_output, dict) and source_output_key in source_output:
                        inputs[target_input_key] = source_output[source_output_key]
                    else:
                        inputs[target_input_key] = source_output
        
        return inputs

@celery.task
def cleanup_old_runs():
    """Cleanup old workflow runs (retention policy)"""
    try:
        from datetime import timedelta
        
        # Delete runs older than 90 days
        cutoff_date = datetime.utcnow() - timedelta(days=90)
        
        old_runs = Run.query.filter(
            Run.finished_at < cutoff_date,
            Run.status.in_(['completed', 'failed', 'cancelled'])
        ).all()
        
        for run in old_runs:
            db.session.delete(run)
        
        db.session.commit()
        
        logger.info("Cleanup completed", deleted_runs=len(old_runs))
        
    except Exception as e:
        logger.error("Cleanup failed", error=str(e))
        raise

@celery.task
def schedule_workflow(workflow_id, cron_expression, payload=None):
    """Schedule a workflow to run based on cron expression"""
    try:
        workflow = Workflow.query.get(workflow_id)
        if not workflow or not workflow.published:
            logger.warning("Workflow not found or not published", workflow_id=workflow_id)
            return
        
        # Create run
        run = Run(
            workflow_id=workflow_id,
            version=workflow.version,
            triggered_by='schedule',
            trigger_payload_json=payload or {}
        )
        db.session.add(run)
        db.session.commit()
        
        # Execute workflow
        execute_workflow_task.delay(run.id)
        
        logger.info("Scheduled workflow executed", workflow_id=workflow_id, run_id=run.id)
        
    except Exception as e:
        logger.error("Scheduled workflow execution failed", 
                    workflow_id=workflow_id, 
                    error=str(e))
        raise