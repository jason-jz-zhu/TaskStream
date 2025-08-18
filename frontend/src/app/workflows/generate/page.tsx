'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { Button } from '@/components/ui/button'
import { ArrowLeft, Sparkles, Wand2, ArrowRight } from 'lucide-react'
import Link from 'next/link'

// Predefined templates for common use cases
const templates = [
  {
    id: 'customer-support',
    name: 'Customer Support Automation',
    description: 'Handle customer inquiries with AI-powered responses',
    prompt: 'Create a workflow that receives customer support emails, categorizes them by urgency and topic, drafts appropriate responses using AI, and sends them after human review'
  },
  {
    id: 'content-pipeline',
    name: 'Content Generation Pipeline',
    description: 'Generate and optimize content for multiple platforms',
    prompt: 'Build a workflow that takes a topic, generates blog content with AI, optimizes it for SEO, creates social media posts, and schedules publication'
  },
  {
    id: 'data-analysis',
    name: 'Data Analysis & Reporting',
    description: 'Analyze data and generate insights automatically',
    prompt: 'Create a workflow that fetches data from an API, processes it, generates insights using AI, creates visualizations, and sends a report via email'
  },
  {
    id: 'document-processing',
    name: 'Document Processing',
    description: 'Extract and process information from documents',
    prompt: 'Build a workflow that receives documents, extracts text, identifies key information using AI, stores structured data, and sends notifications'
  }
]

export default function GenerateWorkflowPage() {
  const router = useRouter()
  const [userInput, setUserInput] = useState('')
  const [isGenerating, setIsGenerating] = useState(false)
  const [generatedWorkflow, setGeneratedWorkflow] = useState<any>(null)
  const [selectedTemplate, setSelectedTemplate] = useState<string | null>(null)

  const generateWorkflow = async () => {
    setIsGenerating(true)
    
    // Simulate AI generation - in production, this would call an LLM API
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    // Parse the user input and generate workflow structure
    const workflow = analyzeAndGenerateWorkflow(userInput)
    
    setGeneratedWorkflow(workflow)
    setIsGenerating(false)
  }

  const analyzeAndGenerateWorkflow = (input: string) => {
    const lowerInput = input.toLowerCase()
    
    // Detect key patterns and generate appropriate nodes
    const nodes = []
    const edges = []
    let nodeId = 1
    let yPosition = 100
    
    // Always start with a trigger
    nodes.push({
      id: `${nodeId}`,
      type: 'input',
      position: { x: 100, y: yPosition },
      data: { 
        label: detectTriggerType(lowerInput),
        type: 'trigger'
      }
    })
    const triggerId = `${nodeId}`
    nodeId++
    
    // Detect input/data sources
    if (lowerInput.includes('email') || lowerInput.includes('message')) {
      nodes.push({
        id: `${nodeId}`,
        position: { x: 300, y: yPosition },
        data: { 
          label: 'Email Receiver',
          type: 'email_ingest'
        }
      })
      edges.push({ id: `e${triggerId}-${nodeId}`, source: triggerId, target: `${nodeId}` })
      nodeId++
    }
    
    if (lowerInput.includes('api') || lowerInput.includes('fetch') || lowerInput.includes('data')) {
      nodes.push({
        id: `${nodeId}`,
        position: { x: 300, y: yPosition + 100 },
        data: { 
          label: 'Fetch Data',
          type: 'http'
        }
      })
      edges.push({ id: `e${triggerId}-${nodeId}`, source: triggerId, target: `${nodeId}` })
      nodeId++
    }
    
    // Detect AI/LLM processing
    if (lowerInput.includes('ai') || lowerInput.includes('gpt') || lowerInput.includes('analyze') || 
        lowerInput.includes('generate') || lowerInput.includes('classify') || lowerInput.includes('summarize')) {
      const llmLabel = detectLLMPurpose(lowerInput)
      nodes.push({
        id: `${nodeId}`,
        position: { x: 500, y: yPosition },
        data: { 
          label: llmLabel,
          type: 'llm',
          config: {
            provider: 'openai',
            model: 'gpt-3.5-turbo',
            prompt: generatePromptFromContext(lowerInput, llmLabel)
          }
        }
      })
      
      // Connect to previous node
      if (nodeId > 2) {
        edges.push({ id: `e${nodeId-1}-${nodeId}`, source: `${nodeId-1}`, target: `${nodeId}` })
      }
      nodeId++
    }
    
    // Detect conditional logic
    if (lowerInput.includes('if') || lowerInput.includes('condition') || lowerInput.includes('check') || 
        lowerInput.includes('filter') || lowerInput.includes('categorize')) {
      nodes.push({
        id: `${nodeId}`,
        position: { x: 700, y: yPosition },
        data: { 
          label: 'Decision Branch',
          type: 'branch'
        }
      })
      edges.push({ id: `e${nodeId-1}-${nodeId}`, source: `${nodeId-1}`, target: `${nodeId}` })
      nodeId++
    }
    
    // Detect human review
    if (lowerInput.includes('review') || lowerInput.includes('approve') || lowerInput.includes('manual')) {
      nodes.push({
        id: `${nodeId}`,
        position: { x: 900, y: yPosition },
        data: { 
          label: 'Human Review',
          type: 'human_review'
        }
      })
      edges.push({ id: `e${nodeId-1}-${nodeId}`, source: `${nodeId-1}`, target: `${nodeId}` })
      nodeId++
    }
    
    // Detect storage/database operations
    if (lowerInput.includes('store') || lowerInput.includes('save') || lowerInput.includes('database')) {
      nodes.push({
        id: `${nodeId}`,
        position: { x: 1100, y: yPosition },
        data: { 
          label: 'Store Data',
          type: 'storage'
        }
      })
      edges.push({ id: `e${nodeId-1}-${nodeId}`, source: `${nodeId-1}`, target: `${nodeId}` })
      nodeId++
    }
    
    // Detect output/notification
    if (lowerInput.includes('send') || lowerInput.includes('notify') || lowerInput.includes('email') || 
        lowerInput.includes('report') || lowerInput.includes('alert')) {
      nodes.push({
        id: `${nodeId}`,
        type: 'output',
        position: { x: 1300, y: yPosition },
        data: { 
          label: detectOutputType(lowerInput),
          type: 'email_send'
        }
      })
      edges.push({ id: `e${nodeId-1}-${nodeId}`, source: `${nodeId-1}`, target: `${nodeId}` })
      nodeId++
    }
    
    return {
      name: generateWorkflowName(lowerInput),
      description: `Automated workflow: ${input}`,
      nodes,
      edges
    }
  }

  const detectTriggerType = (input: string): string => {
    if (input.includes('schedule') || input.includes('daily') || input.includes('hourly')) {
      return 'Scheduled Trigger'
    }
    if (input.includes('webhook') || input.includes('api')) {
      return 'Webhook Trigger'
    }
    if (input.includes('email')) {
      return 'Email Trigger'
    }
    return 'Manual Trigger'
  }

  const detectLLMPurpose = (input: string): string => {
    if (input.includes('classify') || input.includes('categorize')) {
      return 'AI Classifier'
    }
    if (input.includes('summarize')) {
      return 'AI Summarizer'
    }
    if (input.includes('generate') || input.includes('create')) {
      return 'AI Generator'
    }
    if (input.includes('analyze')) {
      return 'AI Analyzer'
    }
    if (input.includes('extract')) {
      return 'AI Extractor'
    }
    return 'AI Processor'
  }

  const detectOutputType = (input: string): string => {
    if (input.includes('email')) {
      return 'Send Email'
    }
    if (input.includes('notification') || input.includes('notify')) {
      return 'Send Notification'
    }
    if (input.includes('report')) {
      return 'Generate Report'
    }
    if (input.includes('alert')) {
      return 'Send Alert'
    }
    return 'Send Response'
  }

  const generateWorkflowName = (input: string): string => {
    const words = input.split(' ').slice(0, 5)
    return words.map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ') + ' Workflow'
  }

  const generatePromptFromContext = (input: string, purpose: string): string => {
    const basePrompts = {
      'AI Classifier': 'Classify the following input into appropriate categories: {input}',
      'AI Summarizer': 'Provide a concise summary of the following: {input}',
      'AI Generator': 'Generate content based on the following requirements: {input}',
      'AI Analyzer': 'Analyze the following data and provide insights: {input}',
      'AI Extractor': 'Extract key information from the following: {input}',
      'AI Processor': 'Process the following input and provide a response: {input}'
    }
    return basePrompts[purpose] || basePrompts['AI Processor']
  }

  const createWorkflow = () => {
    // In production, this would save the workflow to the backend
    // For now, redirect to the editor with the generated workflow
    localStorage.setItem('generatedWorkflow', JSON.stringify(generatedWorkflow))
    router.push('/workflows/new?generated=true')
  }

  const useTemplate = (template: any) => {
    setUserInput(template.prompt)
    setSelectedTemplate(template.id)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-primary-100">
      <div className="max-w-4xl mx-auto p-8">
        {/* Header */}
        <div className="mb-8">
          <Link href="/dashboard">
            <Button variant="ghost" size="sm" className="mb-4">
              <ArrowLeft className="h-4 w-4 mr-2" />
              Back to Dashboard
            </Button>
          </Link>
          <h1 className="text-4xl font-bold text-gray-900 mb-4 flex items-center">
            <Sparkles className="h-8 w-8 mr-3 text-primary-600" />
            AI Workflow Generator
          </h1>
          <p className="text-lg text-gray-600">
            Describe what you want to automate, and AI will generate a complete workflow for you.
          </p>
        </div>

        {!generatedWorkflow ? (
          <>
            {/* Input Section */}
            <div className="bg-white rounded-xl shadow-lg p-8 mb-8">
              <label className="block text-sm font-medium text-gray-700 mb-4">
                Describe your workflow needs
              </label>
              <textarea
                value={userInput}
                onChange={(e) => setUserInput(e.target.value)}
                placeholder="Example: I need a workflow that receives customer support emails, categorizes them by urgency, generates AI responses for common questions, and sends them after human approval..."
                className="w-full h-32 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none"
              />
              <div className="mt-4 flex justify-between items-center">
                <span className="text-sm text-gray-500">
                  Be specific about triggers, data sources, AI processing, and outputs
                </span>
                <Button 
                  onClick={generateWorkflow} 
                  disabled={!userInput || isGenerating}
                  className="min-w-[150px]"
                >
                  {isGenerating ? (
                    <>
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2" />
                      Generating...
                    </>
                  ) : (
                    <>
                      <Wand2 className="h-4 w-4 mr-2" />
                      Generate Workflow
                    </>
                  )}
                </Button>
              </div>
            </div>

            {/* Template Suggestions */}
            <div>
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                Or start with a template:
              </h3>
              <div className="grid md:grid-cols-2 gap-4">
                {templates.map((template) => (
                  <div
                    key={template.id}
                    className={`bg-white rounded-lg p-6 cursor-pointer transition-all hover:shadow-lg border-2 ${
                      selectedTemplate === template.id ? 'border-primary-500' : 'border-transparent'
                    }`}
                    onClick={() => useTemplate(template)}
                  >
                    <h4 className="font-semibold text-gray-900 mb-2">{template.name}</h4>
                    <p className="text-sm text-gray-600 mb-3">{template.description}</p>
                    <Button variant="secondary" size="sm">
                      Use This Template
                      <ArrowRight className="h-4 w-4 ml-2" />
                    </Button>
                  </div>
                ))}
              </div>
            </div>
          </>
        ) : (
          /* Generated Workflow Preview */
          <div className="bg-white rounded-xl shadow-lg p-8">
            <div className="mb-6">
              <h2 className="text-2xl font-bold text-gray-900 mb-2">
                {generatedWorkflow.name}
              </h2>
              <p className="text-gray-600">{generatedWorkflow.description}</p>
            </div>

            <div className="bg-gray-50 rounded-lg p-6 mb-6">
              <h3 className="font-semibold text-gray-900 mb-4">Generated Workflow Structure:</h3>
              <div className="space-y-3">
                {generatedWorkflow.nodes.map((node: any, index: number) => (
                  <div key={node.id} className="flex items-center">
                    <div className="w-8 h-8 rounded-full bg-primary-100 text-primary-600 flex items-center justify-center text-sm font-semibold">
                      {index + 1}
                    </div>
                    <div className="ml-3 flex-1">
                      <span className="font-medium">{node.data.label}</span>
                      <span className="text-sm text-gray-500 ml-2">({node.data.type})</span>
                    </div>
                    {index < generatedWorkflow.nodes.length - 1 && (
                      <ArrowRight className="h-4 w-4 text-gray-400" />
                    )}
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
              <p className="text-sm text-blue-800">
                <strong>AI Analysis Complete!</strong> Your workflow includes {generatedWorkflow.nodes.length} nodes 
                and {generatedWorkflow.edges.length} connections. You can customize it further in the workflow editor.
              </p>
            </div>

            <div className="flex space-x-4">
              <Button onClick={createWorkflow} className="flex-1">
                <Sparkles className="h-4 w-4 mr-2" />
                Create This Workflow
              </Button>
              <Button 
                variant="secondary" 
                onClick={() => {
                  setGeneratedWorkflow(null)
                  setUserInput('')
                }}
                className="flex-1"
              >
                Generate Another
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}