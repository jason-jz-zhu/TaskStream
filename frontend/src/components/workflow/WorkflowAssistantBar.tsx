'use client'

import { useState, useRef, useEffect } from 'react'
import { 
  Send, 
  Bot,
  Mic,
  Sparkles,
  X,
  ChevronUp,
  ChevronDown,
  Paperclip,
  Volume2,
  Check,
  AlertCircle,
  Plus,
  GitBranch,
  Zap,
  Shield,
  Database,
  RefreshCw
} from 'lucide-react'

interface Message {
  id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  timestamp: Date
  suggestion?: WorkflowSuggestion
}

interface WorkflowSuggestion {
  type: 'add_node' | 'add_connection' | 'modify_node' | 'add_branch' | 'optimize'
  title: string
  description: string
  preview: {
    nodes?: any[]
    edges?: any[]
    modifications?: any[]
  }
  actions: SuggestionAction[]
}

interface SuggestionAction {
  id: string
  type: string
  description: string
  icon?: any
  data?: any
}

interface WorkflowAssistantBarProps {
  workflowData?: any
  onSuggestion?: (suggestion: any) => void
  onApplyChanges?: (changes: any) => void
}

export default function WorkflowAssistantBar({ 
  workflowData, 
  onSuggestion,
  onApplyChanges 
}: WorkflowAssistantBarProps) {
  const [isExpanded, setIsExpanded] = useState(false)
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      role: 'assistant',
      content: 'Hi! I can help you build and optimize your workflow. Ask me anything!',
      timestamp: new Date()
    }
  ])
  const [input, setInput] = useState('')
  const [isTyping, setIsTyping] = useState(false)
  const [pendingSuggestion, setPendingSuggestion] = useState<WorkflowSuggestion | null>(null)
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSend = async () => {
    if (!input.trim()) return

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      timestamp: new Date()
    }

    setMessages(prev => [...prev, userMessage])
    setInput('')
    setIsTyping(true)

    // Simulate AI response with suggestions
    setTimeout(() => {
      const response = generateResponseWithSuggestion(input, workflowData)
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.content,
        timestamp: new Date(),
        suggestion: response.suggestion
      }
      setMessages(prev => [...prev, assistantMessage])
      setIsTyping(false)
      
      if (response.suggestion) {
        setPendingSuggestion(response.suggestion)
      }
    }, 1500)
  }

  const generateResponseWithSuggestion = (query: string, workflow: any) => {
    const lowerQuery = query.toLowerCase()
    
    if (lowerQuery.includes('optimize')) {
      return {
        content: 'I\'ve analyzed your workflow and identified several optimization opportunities. Here\'s what I recommend:',
        suggestion: {
          type: 'optimize' as const,
          title: 'Workflow Optimization Plan',
          description: 'Implement parallel processing and caching to improve performance',
          preview: {
            modifications: [
              { id: '2', type: 'parallel', description: 'Run LLM Classifier in parallel with data fetch' },
              { id: '3', type: 'cache', description: 'Add caching layer for repeated classifications' },
              { id: '4', type: 'batch', description: 'Batch process up to 10 emails at once' }
            ]
          },
          actions: [
            {
              id: 'parallel-1',
              type: 'add_node',
              description: 'Add Parallel Processor node',
              icon: GitBranch,
              data: {
                nodeType: 'parallel_processor',
                position: { x: 600, y: 200 },
                config: { maxParallel: 5 }
              }
            },
            {
              id: 'cache-1',
              type: 'add_node',
              description: 'Add Cache node for LLM responses',
              icon: Database,
              data: {
                nodeType: 'cache',
                position: { x: 450, y: 150 },
                config: { ttl: 3600, maxSize: 1000 }
              }
            },
            {
              id: 'batch-1',
              type: 'modify_node',
              description: 'Enable batch processing on Email Trigger',
              icon: Zap,
              data: {
                nodeId: '1',
                updates: { batchSize: 10, batchTimeout: 5000 }
              }
            }
          ]
        }
      }
    }
    
    if (lowerQuery.includes('error handling') || lowerQuery.includes('error')) {
      return {
        content: 'I\'ll add comprehensive error handling to make your workflow more robust:',
        suggestion: {
          type: 'add_node' as const,
          title: 'Add Error Handling',
          description: 'Implement retry logic and fallback mechanisms',
          preview: {
            nodes: [
              {
                id: 'error-handler-1',
                type: 'error_handler',
                data: { label: 'Error Handler' },
                position: { x: 900, y: 300 }
              },
              {
                id: 'retry-1',
                type: 'retry',
                data: { label: 'Retry Logic' },
                position: { x: 1100, y: 300 }
              }
            ],
            edges: [
              { id: 'e-err-1', source: '3', target: 'error-handler-1', label: 'On Error' },
              { id: 'e-err-2', source: 'error-handler-1', target: 'retry-1' }
            ]
          },
          actions: [
            {
              id: 'error-1',
              type: 'add_node',
              description: 'Add Error Handler with logging',
              icon: AlertCircle,
              data: {
                nodeType: 'error_handler',
                position: { x: 900, y: 300 },
                config: { logLevel: 'error', alertChannel: 'slack' }
              }
            },
            {
              id: 'retry-1',
              type: 'add_node',
              description: 'Add Retry mechanism (3 attempts)',
              icon: RefreshCw,
              data: {
                nodeType: 'retry',
                position: { x: 1100, y: 300 },
                config: { maxAttempts: 3, backoffMultiplier: 2 }
              }
            },
            {
              id: 'dlq-1',
              type: 'add_node',
              description: 'Add Dead Letter Queue for failed items',
              icon: Shield,
              data: {
                nodeType: 'dead_letter_queue',
                position: { x: 1300, y: 300 },
                config: { storage: 's3', retention: '7d' }
              }
            }
          ]
        }
      }
    }
    
    if (lowerQuery.includes('add') && (lowerQuery.includes('quality') || lowerQuery.includes('validation'))) {
      return {
        content: 'I\'ll add data quality checks to ensure your workflow processes valid data:',
        suggestion: {
          type: 'add_node' as const,
          title: 'Add Data Quality Gates',
          description: 'Validate and clean data before processing',
          preview: {
            nodes: [
              {
                id: 'validator-1',
                type: 'validator',
                data: { label: 'Email Validator' },
                position: { x: 250, y: 100 }
              },
              {
                id: 'cleaner-1',
                type: 'data_cleaner',
                data: { label: 'Data Cleaner' },
                position: { x: 250, y: 200 }
              }
            ]
          },
          actions: [
            {
              id: 'validate-1',
              type: 'add_node',
              description: 'Add Email Validation node',
              icon: Shield,
              data: {
                nodeType: 'validator',
                position: { x: 250, y: 100 },
                config: {
                  rules: [
                    { field: 'email', type: 'email' },
                    { field: 'subject', type: 'required' },
                    { field: 'body', type: 'minLength', value: 10 }
                  ]
                }
              }
            },
            {
              id: 'clean-1',
              type: 'add_node',
              description: 'Add Data Cleaner for preprocessing',
              icon: Sparkles,
              data: {
                nodeType: 'data_cleaner',
                position: { x: 250, y: 200 },
                config: {
                  removeHtml: true,
                  normalizeWhitespace: true,
                  removeSpecialChars: false
                }
              }
            }
          ]
        }
      }
    }
    
    // Default response
    return {
      content: `I understand you want to: "${query}". Let me help you with that. What specific aspect would you like to focus on?`,
      suggestion: null
    }
  }

  const handleApplySuggestion = () => {
    if (!pendingSuggestion) return
    
    // Apply the changes to the workflow
    if (onApplyChanges) {
      onApplyChanges(pendingSuggestion.actions)
    }
    
    // Add confirmation message
    const confirmMessage: Message = {
      id: Date.now().toString(),
      role: 'system',
      content: `✅ Changes applied successfully! Added ${pendingSuggestion.actions.length} modifications to your workflow.`,
      timestamp: new Date()
    }
    setMessages(prev => [...prev, confirmMessage])
    setPendingSuggestion(null)
  }

  const handleRejectSuggestion = () => {
    const rejectMessage: Message = {
      id: Date.now().toString(),
      role: 'system',
      content: '❌ Changes cancelled. How else can I help you?',
      timestamp: new Date()
    }
    setMessages(prev => [...prev, rejectMessage])
    setPendingSuggestion(null)
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const ActionIcon = ({ type }: { type: string }) => {
    switch(type) {
      case 'add_node': return <Plus className="h-4 w-4" />
      case 'modify_node': return <RefreshCw className="h-4 w-4" />
      case 'add_connection': return <GitBranch className="h-4 w-4" />
      default: return <Zap className="h-4 w-4" />
    }
  }

  return (
    <div className={`fixed bottom-0 left-0 right-0 bg-white border-t transition-all duration-300 z-40 ${
      isExpanded ? 'h-[500px]' : 'h-16'
    }`}>
      {/* Header Bar */}
      <div className="h-16 px-4 flex items-center justify-between bg-gradient-to-r from-blue-500 via-purple-500 to-purple-600">
        <div className="flex items-center space-x-3">
          <div className="relative">
            <Bot className="h-6 w-6 text-white" />
            <Sparkles className="h-3 w-3 absolute -top-1 -right-1 text-yellow-300" />
          </div>
          <span className="text-white font-semibold text-lg">AI Workflow Assistant</span>
          {!isExpanded && (
            <span className="text-white/80 text-sm ml-4">Ask me anything about your workflow...</span>
          )}
        </div>
        
        <div className="flex items-center space-x-2">
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="text-white hover:bg-white/20 p-2 rounded-lg transition-colors"
          >
            {isExpanded ? <ChevronDown className="h-5 w-5" /> : <ChevronUp className="h-5 w-5" />}
          </button>
        </div>
      </div>

      {/* Expanded Content */}
      {isExpanded && (
        <div className="flex flex-col h-[calc(100%-4rem)]">
          {/* Messages Area */}
          <div className="flex-1 overflow-y-auto p-4 bg-gray-50">
            <div className="max-w-4xl mx-auto space-y-4">
              {messages.map((message) => (
                <div key={message.id}>
                  <div className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                    <div className={`max-w-2xl ${message.role === 'user' ? 'order-2' : ''}`}>
                      <div className={`inline-block rounded-2xl px-4 py-2 ${
                        message.role === 'user' 
                          ? 'bg-blue-500 text-white' 
                          : message.role === 'system'
                          ? 'bg-green-50 border border-green-200 text-green-800'
                          : 'bg-white border border-gray-200 text-gray-800'
                      }`}>
                        <p className="text-sm">{message.content}</p>
                      </div>
                      <p className="text-xs text-gray-400 mt-1 px-2">
                        {message.timestamp.toLocaleTimeString()}
                      </p>
                    </div>
                  </div>
                  
                  {/* Suggestion Card */}
                  {message.suggestion && (
                    <div className="mt-4 mx-auto max-w-2xl">
                      <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-4">
                        <div className="flex items-start justify-between mb-3">
                          <div>
                            <h4 className="font-semibold text-gray-900">{message.suggestion.title}</h4>
                            <p className="text-sm text-gray-600 mt-1">{message.suggestion.description}</p>
                          </div>
                        </div>
                        
                        {/* Actions List */}
                        <div className="space-y-2 mb-4">
                          {message.suggestion.actions.map((action) => (
                            <div key={action.id} className="flex items-center space-x-3 p-2 bg-gray-50 rounded-lg">
                              <div className="flex-shrink-0 w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                                <ActionIcon type={action.type} />
                              </div>
                              <span className="text-sm text-gray-700">{action.description}</span>
                            </div>
                          ))}
                        </div>
                        
                        {/* Action Buttons */}
                        {pendingSuggestion?.actions[0]?.id === message.suggestion.actions[0]?.id && (
                          <div className="flex space-x-2">
                            <button
                              onClick={handleApplySuggestion}
                              className="flex-1 bg-blue-500 text-white rounded-lg px-4 py-2 text-sm font-medium hover:bg-blue-600 transition-colors flex items-center justify-center space-x-2"
                            >
                              <Check className="h-4 w-4" />
                              <span>Apply Changes</span>
                            </button>
                            <button
                              onClick={handleRejectSuggestion}
                              className="flex-1 bg-gray-100 text-gray-700 rounded-lg px-4 py-2 text-sm font-medium hover:bg-gray-200 transition-colors flex items-center justify-center space-x-2"
                            >
                              <X className="h-4 w-4" />
                              <span>Cancel</span>
                            </button>
                          </div>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              ))}
              
              {isTyping && (
                <div className="flex justify-start">
                  <div className="bg-white border border-gray-200 rounded-2xl px-4 py-2">
                    <div className="flex space-x-1">
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                    </div>
                  </div>
                </div>
              )}
              
              <div ref={messagesEndRef} />
            </div>
          </div>

          {/* Input Area */}
          <div className="border-t bg-white p-4">
            <div className="max-w-4xl mx-auto">
              <div className="flex items-center space-x-2">
                <button className="text-gray-400 hover:text-gray-600 transition-colors">
                  <Paperclip className="h-5 w-5" />
                </button>
                
                <div className="flex-1 relative">
                  <input
                    ref={inputRef}
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder="Ask anything..."
                    className="w-full px-4 py-2 pr-10 bg-gray-100 rounded-full text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:bg-white transition-all"
                  />
                  <button 
                    className="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 transition-colors"
                  >
                    <Mic className="h-5 w-5" />
                  </button>
                </div>
                
                <button
                  onClick={handleSend}
                  disabled={!input.trim() || isTyping}
                  className="bg-blue-500 text-white rounded-full p-2 hover:bg-blue-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <Send className="h-5 w-5" />
                </button>
                
                <button className="text-gray-400 hover:text-gray-600 transition-colors">
                  <Volume2 className="h-5 w-5" />
                </button>
              </div>
              
              {/* Quick Actions */}
              <div className="flex items-center space-x-2 mt-3">
                <span className="text-xs text-gray-500">Suggestions:</span>
                {['Add a node', 'Connect nodes', 'Optimize workflow', 'Add error handling'].map((suggestion, idx) => (
                  <button
                    key={idx}
                    onClick={() => setInput(suggestion)}
                    className="text-xs px-3 py-1 bg-gray-100 hover:bg-gray-200 rounded-full transition-colors"
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Collapsed Input Bar */}
      {!isExpanded && (
        <div className="absolute inset-0 flex items-center px-4 pointer-events-none">
          <div className="flex-1 max-w-4xl mx-auto ml-auto mr-32">
            <div className="relative pointer-events-auto">
              <input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                onFocus={() => setIsExpanded(true)}
                placeholder="Ask anything..."
                className="w-full px-4 py-2 pr-10 bg-white/90 backdrop-blur rounded-full text-sm focus:outline-none focus:ring-2 focus:ring-white/50 transition-all"
              />
              <button 
                className="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 transition-colors"
              >
                <Mic className="h-5 w-5" />
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}