'use client'

import { useState, useRef, useEffect } from 'react'
import { 
  MessageCircle, 
  X, 
  Send, 
  Bot, 
  User,
  Sparkles,
  Minimize2,
  Maximize2,
  HelpCircle,
  Zap,
  AlertCircle
} from 'lucide-react'

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  suggestions?: string[]
}

interface WorkflowAssistantProps {
  workflowData?: any
  onSuggestion?: (suggestion: any) => void
}

export default function WorkflowAssistant({ workflowData, onSuggestion }: WorkflowAssistantProps) {
  const [isOpen, setIsOpen] = useState(false)
  const [isMinimized, setIsMinimized] = useState(false)
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      role: 'assistant',
      content: 'Hi! I\'m your AI Workflow Assistant. I can help you:\n\n• Understand your workflow\n• Add or modify nodes\n• Optimize performance\n• Debug issues\n• Suggest improvements\n\nWhat would you like help with?',
      timestamp: new Date(),
      suggestions: [
        'Explain this workflow',
        'Add a data quality check',
        'Optimize for performance',
        'Add error handling'
      ]
    }
  ])
  const [input, setInput] = useState('')
  const [isTyping, setIsTyping] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)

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

    // Simulate AI response - in production, this would call an API
    setTimeout(() => {
      const response = generateResponse(input, workflowData)
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.content,
        timestamp: new Date(),
        suggestions: response.suggestions
      }
      setMessages(prev => [...prev, assistantMessage])
      setIsTyping(false)
    }, 1500)
  }

  const generateResponse = (query: string, workflow: any) => {
    const lowerQuery = query.toLowerCase()
    
    // Context-aware responses based on the query
    if (lowerQuery.includes('explain') || lowerQuery.includes('what does')) {
      return {
        content: `This workflow "${workflow?.name || 'Email Triage Assistant'}" is designed to automate email processing. Here's how it works:\n\n1. **Email Trigger**: Monitors incoming emails\n2. **LLM Classifier**: Uses AI to categorize emails by urgency and topic\n3. **Branch (Urgent?)**: Routes urgent emails for immediate handling\n4. **Draft Response**: Generates appropriate responses\n5. **Human Review**: Allows manual approval before sending\n6. **Send Email**: Delivers the approved response\n\nThe workflow ensures important emails are prioritized while maintaining human oversight.`,
        suggestions: ['Add more classification categories', 'Include sentiment analysis', 'Add auto-reply for common queries']
      }
    }
    
    if (lowerQuery.includes('quality') || lowerQuery.includes('validation')) {
      return {
        content: `I can help you add data quality checks to your workflow. Here are some options:\n\n**1. Schema Validation Node**\n- Validates email format and required fields\n- Checks for suspicious patterns\n\n**2. Content Quality Gate**\n- Ensures message completeness\n- Flags potentially sensitive information\n\n**3. Anomaly Detection**\n- Identifies unusual email patterns\n- Detects potential spam or phishing\n\nWould you like me to add any of these nodes to your workflow?`,
        suggestions: ['Add schema validation', 'Add anomaly detection', 'Add content filtering']
      }
    }
    
    if (lowerQuery.includes('optimize') || lowerQuery.includes('performance')) {
      return {
        content: `Here are performance optimization suggestions for your workflow:\n\n**Current Analysis:**\n- Processing time: ~2-3 seconds per email\n- Bottleneck: LLM classification step\n\n**Optimization Options:**\n1. **Batch Processing**: Process multiple emails together\n2. **Caching**: Store responses for similar queries\n3. **Parallel Processing**: Run independent nodes simultaneously\n4. **Model Optimization**: Use a faster model for initial triage\n\nImplementing these could reduce processing time by 40-60%.`,
        suggestions: ['Enable batch processing', 'Add caching layer', 'Use parallel branches']
      }
    }
    
    if (lowerQuery.includes('error') || lowerQuery.includes('debug')) {
      return {
        content: `Let me help you add robust error handling:\n\n**Recommended Error Handling:**\n1. **Retry Logic**: Auto-retry failed API calls\n2. **Dead Letter Queue**: Store failed messages for review\n3. **Fallback Paths**: Alternative routes when nodes fail\n4. **Alert System**: Notify team of critical failures\n\n**Current Issues Detected:**\n- No retry policy on LLM node\n- Missing error boundaries on email sender\n\nShall I add error handling nodes to your workflow?`,
        suggestions: ['Add retry policy', 'Create fallback path', 'Add error notifications']
      }
    }
    
    if (lowerQuery.includes('add') || lowerQuery.includes('new node')) {
      return {
        content: `I can help you add new nodes to enhance your workflow. Based on your current setup, here are relevant additions:\n\n**Recommended Nodes:**\n1. **Sentiment Analysis**: Gauge email tone and urgency\n2. **Auto-Responder**: Handle FAQ-type queries automatically\n3. **Escalation Path**: Route complex issues to specialists\n4. **Analytics Collector**: Track workflow metrics\n5. **Template Selector**: Choose from pre-approved responses\n\nWhich capability would you like to add?`,
        suggestions: ['Add sentiment analysis', 'Add auto-responder', 'Add analytics', 'Add template selector']
      }
    }
    
    // Default helpful response
    return {
      content: `I understand you're working on the "${workflow?.name || 'Email Triage Assistant'}" workflow. I can help you:\n\n• Add new processing nodes\n• Optimize performance\n• Implement error handling\n• Set up monitoring\n• Create test scenarios\n\nWhat specific aspect would you like to improve?`,
      suggestions: ['Show workflow statistics', 'Suggest improvements', 'Test the workflow', 'Export configuration']
    }
  }

  const handleSuggestionClick = (suggestion: string) => {
    setInput(suggestion)
    inputRef.current?.focus()
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  if (!isOpen) {
    return (
      <button
        onClick={() => setIsOpen(true)}
        className="fixed bottom-6 right-6 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-full p-4 shadow-lg hover:shadow-xl transition-all duration-200 hover:scale-105 z-50 group"
      >
        <div className="relative">
          <MessageCircle className="h-6 w-6" />
          <Sparkles className="h-3 w-3 absolute -top-1 -right-1 text-yellow-300 group-hover:animate-pulse" />
        </div>
      </button>
    )
  }

  return (
    <div className={`fixed bottom-6 right-6 bg-white rounded-2xl shadow-2xl transition-all duration-300 z-50 ${
      isMinimized ? 'w-80 h-16' : 'w-96 h-[600px]'
    } flex flex-col border border-gray-200`}>
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-t-2xl px-4 py-3 flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <div className="relative">
            <Bot className="h-5 w-5" />
            <div className="absolute -bottom-1 -right-1 w-2 h-2 bg-green-400 rounded-full animate-pulse" />
          </div>
          <span className="font-semibold">AI Workflow Assistant</span>
        </div>
        <div className="flex items-center space-x-2">
          <button
            onClick={() => setIsMinimized(!isMinimized)}
            className="hover:bg-white/20 p-1 rounded transition-colors"
          >
            {isMinimized ? <Maximize2 className="h-4 w-4" /> : <Minimize2 className="h-4 w-4" />}
          </button>
          <button
            onClick={() => setIsOpen(false)}
            className="hover:bg-white/20 p-1 rounded transition-colors"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      </div>

      {!isMinimized && (
        <>
          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {messages.map((message) => (
              <div key={message.id} className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div className={`flex ${message.role === 'user' ? 'flex-row-reverse' : 'flex-row'} items-start space-x-2 max-w-[85%]`}>
                  <div className={`flex-shrink-0 rounded-full p-2 ${
                    message.role === 'user' ? 'bg-blue-100' : 'bg-purple-100'
                  }`}>
                    {message.role === 'user' ? 
                      <User className="h-4 w-4 text-blue-600" /> : 
                      <Bot className="h-4 w-4 text-purple-600" />
                    }
                  </div>
                  <div className={`${message.role === 'user' ? 'mr-2' : 'ml-2'}`}>
                    <div className={`rounded-lg px-4 py-2 ${
                      message.role === 'user' 
                        ? 'bg-blue-600 text-white' 
                        : 'bg-gray-100 text-gray-800'
                    }`}>
                      <p className="text-sm whitespace-pre-wrap">{message.content}</p>
                    </div>
                    {message.suggestions && (
                      <div className="mt-2 space-y-1">
                        {message.suggestions.map((suggestion, idx) => (
                          <button
                            key={idx}
                            onClick={() => handleSuggestionClick(suggestion)}
                            className="block w-full text-left text-xs bg-white border border-gray-200 rounded-lg px-3 py-2 hover:bg-blue-50 hover:border-blue-300 transition-colors"
                          >
                            <Zap className="inline h-3 w-3 text-blue-500 mr-1" />
                            {suggestion}
                          </button>
                        ))}
                      </div>
                    )}
                    <p className="text-xs text-gray-400 mt-1">
                      {message.timestamp.toLocaleTimeString()}
                    </p>
                  </div>
                </div>
              </div>
            ))}
            
            {isTyping && (
              <div className="flex justify-start">
                <div className="flex items-start space-x-2">
                  <div className="flex-shrink-0 rounded-full p-2 bg-purple-100">
                    <Bot className="h-4 w-4 text-purple-600" />
                  </div>
                  <div className="bg-gray-100 rounded-lg px-4 py-2">
                    <div className="flex space-x-1">
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                    </div>
                  </div>
                </div>
              </div>
            )}
            
            <div ref={messagesEndRef} />
          </div>

          {/* Quick Actions */}
          <div className="px-4 py-2 border-t border-gray-200">
            <div className="flex items-center space-x-2 text-xs text-gray-500">
              <HelpCircle className="h-3 w-3" />
              <span>Ask me about nodes, optimization, or debugging</span>
            </div>
          </div>

          {/* Input */}
          <div className="p-4 border-t border-gray-200">
            <div className="flex space-x-2">
              <textarea
                ref={inputRef}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask about your workflow..."
                className="flex-1 resize-none rounded-lg border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                rows={1}
              />
              <button
                onClick={handleSend}
                disabled={!input.trim() || isTyping}
                className="bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-lg px-4 py-2 hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Send className="h-4 w-4" />
              </button>
            </div>
          </div>
        </>
      )}
    </div>
  )
}