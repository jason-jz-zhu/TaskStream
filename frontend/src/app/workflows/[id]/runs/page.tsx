'use client'

import { useParams, useRouter } from 'next/navigation'
import { Button } from '@/components/ui/button'
import { ArrowLeft, Play, RefreshCw, CheckCircle, XCircle, Clock } from 'lucide-react'
import Link from 'next/link'

// Mock run data
const mockRuns = [
  {
    id: '1',
    status: 'completed',
    startedAt: '2024-01-15T10:30:00Z',
    finishedAt: '2024-01-15T10:31:45Z',
    triggeredBy: 'manual',
    duration: 105
  },
  {
    id: '2',
    status: 'failed',
    startedAt: '2024-01-15T09:15:00Z',
    finishedAt: '2024-01-15T09:15:30Z',
    triggeredBy: 'webhook',
    duration: 30,
    error: 'LLM API rate limit exceeded'
  },
  {
    id: '3',
    status: 'running',
    startedAt: '2024-01-15T11:00:00Z',
    triggeredBy: 'schedule',
    duration: null
  }
]

const StatusIcon = ({ status }: { status: string }) => {
  switch (status) {
    case 'completed':
      return <CheckCircle className="h-5 w-5 text-green-500" />
    case 'failed':
      return <XCircle className="h-5 w-5 text-red-500" />
    case 'running':
      return <Clock className="h-5 w-5 text-blue-500 animate-spin" />
    default:
      return <Clock className="h-5 w-5 text-gray-400" />
  }
}

export default function WorkflowRunsPage() {
  const params = useParams()
  const router = useRouter()
  const workflowId = params.id

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <Link href={`/workflows/${workflowId}`}>
              <Button variant="ghost" size="sm">
                <ArrowLeft className="h-4 w-4 mr-2" />
                Back to Editor
              </Button>
            </Link>
            <div>
              <h1 className="text-xl font-semibold">Workflow Runs</h1>
              <p className="text-sm text-gray-500">Email Triage Assistant</p>
            </div>
          </div>
          <Button size="sm">
            <Play className="h-4 w-4 mr-2" />
            New Run
          </Button>
        </div>
      </div>

      {/* Runs List */}
      <div className="max-w-6xl mx-auto p-6">
        <div className="bg-white rounded-lg shadow">
          <div className="px-6 py-4 border-b">
            <h2 className="text-lg font-medium">Recent Runs</h2>
          </div>
          <div className="divide-y">
            {mockRuns.map((run) => (
              <div key={run.id} className="px-6 py-4 hover:bg-gray-50">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-4">
                    <StatusIcon status={run.status} />
                    <div>
                      <div className="flex items-center space-x-2">
                        <span className="font-medium">Run #{run.id}</span>
                        <span className="px-2 py-1 text-xs rounded-full bg-gray-100">
                          {run.triggeredBy}
                        </span>
                      </div>
                      <div className="text-sm text-gray-500 mt-1">
                        Started: {new Date(run.startedAt).toLocaleString()}
                        {run.duration && (
                          <span className="ml-3">Duration: {run.duration}s</span>
                        )}
                      </div>
                      {run.error && (
                        <div className="text-sm text-red-600 mt-1">
                          Error: {run.error}
                        </div>
                      )}
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    {run.status === 'failed' && (
                      <Button variant="ghost" size="sm">
                        <RefreshCw className="h-4 w-4 mr-2" />
                        Retry
                      </Button>
                    )}
                    <Button variant="ghost" size="sm">
                      View Logs
                    </Button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Run Statistics */}
        <div className="grid grid-cols-4 gap-4 mt-6">
          <div className="bg-white p-4 rounded-lg shadow">
            <div className="text-2xl font-bold text-green-600">85%</div>
            <div className="text-sm text-gray-600">Success Rate</div>
          </div>
          <div className="bg-white p-4 rounded-lg shadow">
            <div className="text-2xl font-bold">47</div>
            <div className="text-sm text-gray-600">Total Runs</div>
          </div>
          <div className="bg-white p-4 rounded-lg shadow">
            <div className="text-2xl font-bold">1.5m</div>
            <div className="text-sm text-gray-600">Avg Duration</div>
          </div>
          <div className="bg-white p-4 rounded-lg shadow">
            <div className="text-2xl font-bold text-blue-600">3</div>
            <div className="text-sm text-gray-600">Active</div>
          </div>
        </div>
      </div>
    </div>
  )
}