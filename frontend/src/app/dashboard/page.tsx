'use client'

import { useAuth } from '@/hooks/useAuth'
import { useQuery } from '@tanstack/react-query'
import { workflowApi } from '@/lib/api'
import { Workflow } from '@/types'
import { Button } from '@/components/ui/button'
import { LoadingSpinner } from '@/components/ui/loading-spinner'
import Link from 'next/link'
import { useState } from 'react'
import { Sparkles } from 'lucide-react'

export default function DashboardPage() {
  const { user, currentOrganization, logout } = useAuth()
  const [selectedTemplate, setSelectedTemplate] = useState<string | null>(null)

  // Fetch workflows for current organization
  const { data: workflowsData, isLoading: workflowsLoading } = useQuery({
    queryKey: ['workflows', currentOrganization?.id],
    queryFn: async () => {
      if (!currentOrganization) return { workflows: [] }
      const response = await workflowApi.list(currentOrganization.id)
      return response.data
    },
    enabled: !!currentOrganization,
  })

  const workflows = workflowsData?.workflows || []

  const templates = [
    {
      id: 'email-triage',
      name: 'Email Triage Assistant',
      description: 'Automatically classify and respond to emails',
      category: 'Email Automation',
      icon: '📧'
    },
    {
      id: 'blog-optimizer',
      name: 'Blog Content Optimizer',
      description: 'Optimize blog content for SEO and readability',
      category: 'Content Generation',
      icon: '📝'
    },
    {
      id: 'data-processor',
      name: 'Data Processing Pipeline',
      description: 'Process and analyze data with AI insights',
      category: 'Data Analysis',
      icon: '📊'
    },
    {
      id: 'social-media',
      name: 'Social Media Manager',
      description: 'Generate and schedule social media content',
      category: 'Social Media',
      icon: '📱'
    }
  ]

  if (!user || !currentOrganization) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                AI Workflow Builder
              </h1>
              <p className="text-sm text-gray-500">
                {currentOrganization.name} • {user.name}
              </p>
            </div>
            <div className="flex items-center space-x-4">
              <Button variant="ghost" onClick={logout}>
                Sign Out
              </Button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid lg:grid-cols-3 gap-8">
          {/* Recent Workflows */}
          <div className="lg:col-span-2">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-bold text-gray-900">Your Workflows</h2>
              <div className="flex space-x-2">
                <Link href="/workflows/generate">
                  <Button variant="secondary">
                    <Sparkles className="h-4 w-4 mr-2" />
                    AI Generate
                  </Button>
                </Link>
                <Link href="/workflows/new">
                  <Button>Create Workflow</Button>
                </Link>
              </div>
            </div>

            {workflowsLoading ? (
              <div className="flex justify-center py-12">
                <LoadingSpinner size="lg" />
              </div>
            ) : workflows.length === 0 ? (
              <div className="text-center py-12 bg-white rounded-lg shadow">
                <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                <h3 className="mt-2 text-sm font-medium text-gray-900">No workflows yet</h3>
                <p className="mt-1 text-sm text-gray-500">Get started by creating a new workflow or using a template.</p>
                <div className="mt-6">
                  <Link href="/workflows/new">
                    <Button>Create Your First Workflow</Button>
                  </Link>
                </div>
              </div>
            ) : (
              <div className="bg-white shadow rounded-lg">
                <div className="px-6 py-4 border-b border-gray-200">
                  <h3 className="text-lg font-medium text-gray-900">Recent Workflows</h3>
                </div>
                <div className="divide-y divide-gray-200">
                  {workflows.slice(0, 5).map((workflow: Workflow) => (
                    <div key={workflow.id} className="px-6 py-4 hover:bg-gray-50">
                      <div className="flex items-center justify-between">
                        <div>
                          <Link href={`/workflows/${workflow.id}`} className="text-lg font-medium text-primary-600 hover:text-primary-800">
                            {workflow.name}
                          </Link>
                          <p className="text-sm text-gray-500">{workflow.description}</p>
                          <div className="flex items-center mt-2 space-x-4 text-xs text-gray-400">
                            <span>Version {workflow.version}</span>
                            <span>{workflow.published ? 'Published' : 'Draft'}</span>
                            <span>Updated {new Date(workflow.updated_at).toLocaleDateString()}</span>
                          </div>
                        </div>
                        <div className="flex items-center space-x-2">
                          <Link href={`/workflows/${workflow.id}`}>
                            <Button variant="ghost" size="sm">Edit</Button>
                          </Link>
                          <Link href={`/workflows/${workflow.id}/runs`}>
                            <Button variant="ghost" size="sm">Runs</Button>
                          </Link>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Templates Sidebar */}
          <div>
            <h2 className="text-xl font-bold text-gray-900 mb-6">Quick Start Templates</h2>
            <div className="space-y-4">
              {templates.map((template) => (
                <div key={template.id} className="bg-white p-4 rounded-lg shadow hover:shadow-md transition-shadow cursor-pointer">
                  <div className="flex items-center mb-3">
                    <span className="text-2xl mr-3">{template.icon}</span>
                    <div>
                      <h3 className="font-medium text-gray-900">{template.name}</h3>
                      <p className="text-xs text-gray-500">{template.category}</p>
                    </div>
                  </div>
                  <p className="text-sm text-gray-600 mb-3">{template.description}</p>
                  <Button size="sm" variant="secondary" className="w-full">
                    Use Template
                  </Button>
                </div>
              ))}
            </div>

            {/* Stats */}
            <div className="mt-8 bg-white p-6 rounded-lg shadow">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Organization Stats</h3>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-sm text-gray-500">Total Workflows</span>
                  <span className="text-sm font-medium text-gray-900">{workflows.length}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-500">Published</span>
                  <span className="text-sm font-medium text-gray-900">
                    {workflows.filter((w: Workflow) => w.published).length}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-500">Draft</span>
                  <span className="text-sm font-medium text-gray-900">
                    {workflows.filter((w: Workflow) => !w.published).length}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}