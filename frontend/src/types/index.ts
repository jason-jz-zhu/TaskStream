export interface User {
  id: number
  email: string
  name: string
  created_at: string
  last_login_at?: string
  is_active: boolean
}

export interface Organization {
  id: number
  name: string
  slug: string
  role: 'owner' | 'editor' | 'runner' | 'viewer'
  joined_at?: string
  created_at: string
  is_active: boolean
}

export interface Workflow {
  id: number
  organization_id: number
  name: string
  slug: string
  description?: string
  version: number
  published: boolean
  created_by: number
  created_at: string
  updated_at: string
  state?: WorkflowState
}

export interface WorkflowState {
  nodes: WorkflowNode[]
  edges: WorkflowEdge[]
  viewport?: {
    x: number
    y: number
    zoom: number
  }
}

export interface WorkflowNode {
  id: string
  type: string
  position: { x: number; y: number }
  data: Record<string, any>
  selected?: boolean
  dragging?: boolean
}

export interface WorkflowEdge {
  id: string
  source: string
  target: string
  sourceHandle?: string
  targetHandle?: string
  type?: string
  animated?: boolean
  style?: Record<string, any>
}

export interface Run {
  id: string
  workflow_id: number
  version: number
  status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled'
  started_at: string
  finished_at?: string
  triggered_by: string
  trigger_payload?: Record<string, any>
  error_message?: string
  correlation_id: string
  logs?: RunLog[]
}

export interface RunLog {
  id: string
  run_id: string
  node_id: string
  node_type: string
  status: 'pending' | 'running' | 'completed' | 'failed' | 'skipped'
  input?: Record<string, any>
  output?: Record<string, any>
  started_at: string
  finished_at?: string
  error_message?: string
  retries: number
  execution_metadata?: Record<string, any>
}

export interface Connection {
  id: number
  organization_id: number
  type: string
  name: string
  description?: string
  metadata?: Record<string, any>
  created_at: string
  updated_at: string
  is_active: boolean
  secrets?: Secret[]
}

export interface Secret {
  id: number
  organization_id: number
  connection_id: number
  key: string
  masked_value: string
  created_at: string
  updated_at: string
}

export interface ApiResponse<T = any> {
  message?: string
  error?: string
  [key: string]: any
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  limit: number
  offset: number
}

// Node type definitions
export interface NodeTypeDefinition {
  type: string
  label: string
  description: string
  category: 'input' | 'transform' | 'output' | 'control' | 'ai'
  icon: string
  color: string
  schema: Record<string, any>
  inputSchema?: Record<string, any>
  outputSchema?: Record<string, any>
}

// Workflow templates
export interface WorkflowTemplate {
  id: string
  name: string
  description: string
  category: string
  tags: string[]
  workflow: WorkflowState
  author: string
  created_at: string
  updated_at: string
}

// Error types
export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
    public code?: string
  ) {
    super(message)
    this.name = 'ApiError'
  }
}