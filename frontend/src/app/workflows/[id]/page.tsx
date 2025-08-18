'use client'

import { useParams, useRouter } from 'next/navigation'
import { useState, useCallback } from 'react'
import ReactFlow, {
  Node,
  Edge,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  addEdge,
  Connection,
  BackgroundVariant,
  MiniMap,
  Panel
} from 'reactflow'
import 'reactflow/dist/style.css'
import { Button } from '@/components/ui/button'
import { ArrowLeft, Save, Play, Plus } from 'lucide-react'
import Link from 'next/link'
import WorkflowAssistantBar from '@/components/workflow/WorkflowAssistantBar'

// Initial demo nodes for the workflow
const initialNodes: Node[] = [
  {
    id: '1',
    type: 'input',
    data: { label: 'Email Trigger' },
    position: { x: 100, y: 100 },
    style: {
      background: '#10B981',
      color: 'white',
      border: '1px solid #059669',
      borderRadius: '8px',
      padding: '10px'
    }
  },
  {
    id: '2',
    data: { label: 'LLM Classifier' },
    position: { x: 400, y: 100 },
    style: {
      background: '#3B82F6',
      color: 'white',
      border: '1px solid #2563EB',
      borderRadius: '8px',
      padding: '10px'
    }
  },
  {
    id: '3',
    data: { label: 'Branch (Urgent?)' },
    position: { x: 700, y: 100 },
    style: {
      background: '#F59E0B',
      color: 'white',
      border: '1px solid #D97706',
      borderRadius: '8px',
      padding: '10px'
    }
  },
  {
    id: '4',
    data: { label: 'Draft Response' },
    position: { x: 1000, y: 50 },
    style: {
      background: '#3B82F6',
      color: 'white',
      border: '1px solid #2563EB',
      borderRadius: '8px',
      padding: '10px'
    }
  },
  {
    id: '5',
    data: { label: 'Human Review' },
    position: { x: 1300, y: 50 },
    style: {
      background: '#8B5CF6',
      color: 'white',
      border: '1px solid #7C3AED',
      borderRadius: '8px',
      padding: '10px'
    }
  },
  {
    id: '6',
    type: 'output',
    data: { label: 'Send Email' },
    position: { x: 1600, y: 50 },
    style: {
      background: '#EF4444',
      color: 'white',
      border: '1px solid #DC2626',
      borderRadius: '8px',
      padding: '10px'
    }
  }
]

const initialEdges: Edge[] = [
  { id: 'e1-2', source: '1', target: '2', animated: true },
  { id: 'e2-3', source: '2', target: '3', animated: true },
  { id: 'e3-4', source: '3', target: '4', animated: true, label: 'Urgent' },
  { id: 'e4-5', source: '4', target: '5', animated: true },
  { id: 'e5-6', source: '5', target: '6', animated: true }
]

// Node types available in the palette
const nodeTypes = [
  { type: 'trigger', label: 'Trigger', color: '#10B981' },
  { type: 'llm', label: 'LLM', color: '#3B82F6' },
  { type: 'email', label: 'Email', color: '#EF4444' },
  { type: 'http', label: 'HTTP', color: '#8B5CF6' },
  { type: 'branch', label: 'Branch', color: '#F59E0B' },
  { type: 'storage', label: 'Storage', color: '#6B7280' }
]

function getNodeColor(nodeType: string): string {
  const colorMap: { [key: string]: string } = {
    'trigger': '#10B981',
    'llm': '#3B82F6',
    'email_ingest': '#EF4444',
    'email_send': '#EF4444',
    'http': '#8B5CF6',
    'branch': '#F59E0B',
    'storage': '#6B7280',
    'human_review': '#8B5CF6',
    'function': '#059669',
    'loop': '#DC2626'
  }
  return colorMap[nodeType] || '#6B7280'
}

export default function WorkflowEditorPage() {
  const params = useParams()
  const router = useRouter()
  const workflowId = params.id
  
  // Check if this is a generated workflow
  const [nodes, setNodes, onNodesChange] = useNodesState(() => {
    if (typeof window !== 'undefined' && workflowId === 'new') {
      const generatedWorkflow = localStorage.getItem('generatedWorkflow')
      if (generatedWorkflow) {
        const workflow = JSON.parse(generatedWorkflow)
        localStorage.removeItem('generatedWorkflow') // Clean up
        return workflow.nodes.map((node: any) => ({
          ...node,
          style: {
            ...node.style,
            background: getNodeColor(node.data.type),
            color: 'white',
            border: `1px solid ${getNodeColor(node.data.type)}`,
            borderRadius: '8px',
            padding: '10px'
          }
        }))
      }
    }
    return initialNodes
  })
  
  const [edges, setEdges, onEdgesChange] = useEdgesState(() => {
    if (typeof window !== 'undefined' && workflowId === 'new') {
      const generatedWorkflow = localStorage.getItem('generatedWorkflow')
      if (generatedWorkflow) {
        const workflow = JSON.parse(generatedWorkflow)
        return workflow.edges.map((edge: any) => ({
          ...edge,
          animated: true
        }))
      }
    }
    return initialEdges
  })
  
  const [selectedNode, setSelectedNode] = useState<Node | null>(null)
  const [workflowName, setWorkflowName] = useState(() => {
    if (typeof window !== 'undefined' && workflowId === 'new') {
      const generatedWorkflow = localStorage.getItem('generatedWorkflow')
      if (generatedWorkflow) {
        const workflow = JSON.parse(generatedWorkflow)
        return workflow.name
      }
    }
    return 'Email Triage Assistant'
  })
  const [isSaving, setIsSaving] = useState(false)

  const onConnect = useCallback(
    (connection: Connection) => {
      const edge = {
        ...connection,
        animated: true,
        style: { stroke: '#94a3b8' }
      }
      setEdges((eds) => addEdge(edge, eds))
    },
    [setEdges]
  )

  const onNodeClick = useCallback((event: React.MouseEvent, node: Node) => {
    setSelectedNode(node)
  }, [])

  const addNode = (type: string, label: string, color: string) => {
    const newNode: Node = {
      id: `${nodes.length + 1}`,
      data: { label: `New ${label}` },
      position: { x: Math.random() * 500 + 100, y: Math.random() * 300 + 100 },
      style: {
        background: color,
        color: 'white',
        border: `1px solid ${color}`,
        borderRadius: '8px',
        padding: '10px'
      }
    }
    setNodes((nds) => [...nds, newNode])
  }

  const handleSave = async () => {
    setIsSaving(true)
    // Simulate saving
    await new Promise(resolve => setTimeout(resolve, 1000))
    setIsSaving(false)
    alert('Workflow saved successfully!')
  }

  const handleRun = () => {
    alert('Starting workflow execution...')
    router.push(`/workflows/${workflowId}/runs`)
  }

  return (
    <div className="h-screen flex flex-col bg-gray-50 relative">
      {/* Header */}
      <div className="bg-white border-b px-4 py-3 flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <Link href="/dashboard">
            <Button variant="ghost" size="sm">
              <ArrowLeft className="h-4 w-4 mr-2" />
              Back
            </Button>
          </Link>
          <div>
            <input
              type="text"
              value={workflowName}
              onChange={(e) => setWorkflowName(e.target.value)}
              className="text-lg font-semibold bg-transparent border-b border-transparent hover:border-gray-300 focus:border-primary-500 focus:outline-none px-1"
            />
            <span className="text-sm text-gray-500 ml-2">v1</span>
          </div>
        </div>
        <div className="flex items-center space-x-2">
          <Button variant="secondary" size="sm" onClick={handleSave} disabled={isSaving}>
            <Save className="h-4 w-4 mr-2" />
            {isSaving ? 'Saving...' : 'Save'}
          </Button>
          <Button size="sm" onClick={handleRun}>
            <Play className="h-4 w-4 mr-2" />
            Run
          </Button>
        </div>
      </div>

      <div className="flex flex-1 overflow-hidden pb-16">
        {/* Node Palette */}
        <div className="w-64 bg-white border-r p-4 overflow-y-auto">
          <h3 className="font-semibold mb-4 text-gray-700">Node Palette</h3>
          <div className="space-y-2">
            {nodeTypes.map((nodeType) => (
              <button
                key={nodeType.type}
                onClick={() => addNode(nodeType.type, nodeType.label, nodeType.color)}
                className="w-full px-3 py-2 text-left rounded-lg border hover:bg-gray-50 transition-colors flex items-center"
                style={{ borderColor: nodeType.color }}
              >
                <div
                  className="w-3 h-3 rounded-full mr-3"
                  style={{ backgroundColor: nodeType.color }}
                />
                <span className="text-sm font-medium">{nodeType.label}</span>
                <Plus className="h-4 w-4 ml-auto text-gray-400" />
              </button>
            ))}
          </div>
          
          {/* Node Properties */}
          {selectedNode && (
            <div className="mt-8 pt-4 border-t">
              <h3 className="font-semibold mb-4 text-gray-700">Node Properties</h3>
              <div className="space-y-3">
                <div>
                  <label className="text-xs text-gray-500">Node ID</label>
                  <p className="text-sm font-medium">{selectedNode.id}</p>
                </div>
                <div>
                  <label className="text-xs text-gray-500">Label</label>
                  <input
                    type="text"
                    value={selectedNode.data.label}
                    onChange={(e) => {
                      setNodes((nds) =>
                        nds.map((node) =>
                          node.id === selectedNode.id
                            ? { ...node, data: { ...node.data, label: e.target.value } }
                            : node
                        )
                      )
                    }}
                    className="w-full px-2 py-1 text-sm border rounded"
                  />
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Workflow Canvas */}
        <div className="flex-1">
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onConnect={onConnect}
            onNodeClick={onNodeClick}
            fitView
          >
            <Background variant={BackgroundVariant.Dots} />
            <Controls />
            <MiniMap 
              style={{
                height: 100,
                width: 150,
              }}
              zoomable
              pannable
            />
            <Panel position="top-right">
              <div className="bg-white px-3 py-2 rounded-lg shadow-sm border text-xs text-gray-600">
                Nodes: {nodes.length} | Edges: {edges.length}
              </div>
            </Panel>
          </ReactFlow>
        </div>
      </div>
      
      {/* AI Workflow Assistant Bar */}
      <WorkflowAssistantBar 
        workflowData={{
          name: workflowName,
          nodes: nodes,
          edges: edges
        }}
        onSuggestion={(suggestion) => {
          // Handle suggestions from the assistant
          console.log('Assistant suggestion:', suggestion)
        }}
        onApplyChanges={(changes) => {
          // Apply the suggested changes to the workflow
          changes.forEach((action: any) => {
            if (action.type === 'add_node') {
              const newNode: Node = {
                id: `node-${Date.now()}-${Math.random()}`,
                data: { 
                  label: action.description.replace('Add ', '').replace(' node', ''),
                  type: action.data.nodeType 
                },
                position: action.data.position || { x: Math.random() * 500 + 100, y: Math.random() * 300 + 100 },
                style: {
                  background: getNodeColor(action.data.nodeType),
                  color: 'white',
                  border: `1px solid ${getNodeColor(action.data.nodeType)}`,
                  borderRadius: '8px',
                  padding: '10px'
                }
              }
              setNodes((nds) => [...nds, newNode])
            } else if (action.type === 'modify_node') {
              setNodes((nds) =>
                nds.map((node) =>
                  node.id === action.data.nodeId
                    ? { ...node, data: { ...node.data, ...action.data.updates } }
                    : node
                )
              )
            } else if (action.type === 'add_connection') {
              const newEdge: Edge = {
                id: `edge-${Date.now()}-${Math.random()}`,
                source: action.data.source,
                target: action.data.target,
                animated: true,
                label: action.data.label
              }
              setEdges((eds) => [...eds, newEdge])
            }
          })
        }}
      />
    </div>
  )
}