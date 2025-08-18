'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { 
  Sparkles, 
  ArrowRight, 
  Play,
  Zap,
  Database,
  GitBranch,
  Shield,
  Globe,
  Server,
  Brain,
  Bot,
  CheckCircle,
  Star,
  ChevronRight,
  Code,
  Layers,
  Workflow,
  Terminal,
  Cloud,
  Lock,
  BarChart3,
  Users,
  MessageSquare,
  Cpu,
  FileCode,
  Package
} from 'lucide-react'
import { Button } from '../ui/button'

const features = [
  {
    icon: <Brain className="h-6 w-6" />,
    title: 'AI-Powered Workflows',
    description: 'Build intelligent workflows with LLMs from OpenAI, Anthropic, Mistral, or run locally with Ollama',
    color: 'from-blue-500 to-purple-500'
  },
  {
    icon: <GitBranch className="h-6 w-6" />,
    title: 'Visual Flow Editor',
    description: 'Drag-and-drop interface to create complex workflows with conditional logic and parallel processing',
    color: 'from-green-500 to-teal-500'
  },
  {
    icon: <Database className="h-6 w-6" />,
    title: 'Data Engineering',
    description: '40+ specialized ETL nodes for data extraction, transformation, quality checks, and loading',
    color: 'from-orange-500 to-red-500'
  },
  {
    icon: <Bot className="h-6 w-6" />,
    title: 'AI Assistant',
    description: 'Interactive assistant that helps you build, optimize, and debug workflows with natural language',
    color: 'from-purple-500 to-pink-500'
  },
  {
    icon: <Shield className="h-6 w-6" />,
    title: 'Enterprise Security',
    description: 'AWS Secrets Manager, encrypted storage, role-based access control, and audit logging',
    color: 'from-indigo-500 to-blue-500'
  },
  {
    icon: <BarChart3 className="h-6 w-6" />,
    title: 'Observability',
    description: 'OpenTelemetry tracing, Prometheus metrics, CloudWatch integration, and SLA monitoring',
    color: 'from-cyan-500 to-blue-500'
  }
]

const useCases = [
  {
    title: 'Customer Support Automation',
    description: 'Auto-classify emails, generate responses, route to agents',
    icon: <MessageSquare />,
    workflow: ['Email Trigger', 'AI Classifier', 'Response Generator', 'Human Review', 'Send']
  },
  {
    title: 'Data Pipeline ETL',
    description: 'Extract from APIs, transform data, validate quality, load to warehouse',
    icon: <Database />,
    workflow: ['API Extract', 'Transform', 'Quality Gate', 'Load Warehouse']
  },
  {
    title: 'Content Generation',
    description: 'Generate blog posts, optimize for SEO, create social media content',
    icon: <FileCode />,
    workflow: ['Topic Input', 'AI Writer', 'SEO Optimizer', 'Multi-Channel Publish']
  },
  {
    title: 'Document Processing',
    description: 'Extract text from PDFs, analyze content, store structured data',
    icon: <Package />,
    workflow: ['Document Upload', 'Text Extraction', 'AI Analysis', 'Database Storage']
  }
]

const templates = [
  { name: 'Email Triage Assistant', category: 'Support', nodes: 6, time: '5 min' },
  { name: 'Customer Analytics Pipeline', category: 'Data', nodes: 21, time: '15 min' },
  { name: 'Content Generator', category: 'Marketing', nodes: 8, time: '10 min' },
  { name: 'Invoice Processor', category: 'Finance', nodes: 12, time: '10 min' }
]

const integrations = [
  { name: 'OpenAI', logo: '🤖' },
  { name: 'Anthropic', logo: '🧠' },
  { name: 'Mistral', logo: '🌟' },
  { name: 'Ollama', logo: '🦙' },
  { name: 'PostgreSQL', logo: '🐘' },
  { name: 'Snowflake', logo: '❄️' },
  { name: 'Kafka', logo: '📨' },
  { name: 'S3', logo: '☁️' }
]

export default function HomePage() {
  const router = useRouter()
  const [activeUseCase, setActiveUseCase] = useState(0)
  const [isAnimating, setIsAnimating] = useState(false)

  useEffect(() => {
    const interval = setInterval(() => {
      setActiveUseCase((prev) => (prev + 1) % useCases.length)
    }, 4000)
    return () => clearInterval(interval)
  }, [])

  const handleGetStarted = () => {
    router.push('/dashboard')
  }

  return (
    <div className="min-h-screen bg-gradient-to-b from-gray-50 to-white">
      {/* Navigation */}
      <nav className="fixed top-0 w-full bg-white/80 backdrop-blur-md border-b z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center space-x-2">
              <Workflow className="h-8 w-8 text-blue-600" />
              <span className="text-xl font-bold">TaskStream</span>
            </div>
            <div className="hidden md:flex items-center space-x-8">
              <a href="#features" className="text-gray-600 hover:text-gray-900 transition">Features</a>
              <a href="#use-cases" className="text-gray-600 hover:text-gray-900 transition">Use Cases</a>
              <a href="#templates" className="text-gray-600 hover:text-gray-900 transition">Templates</a>
              <a href="#pricing" className="text-gray-600 hover:text-gray-900 transition">Pricing</a>
            </div>
            <div className="flex items-center space-x-4">
              <Button variant="secondary" size="sm" onClick={() => router.push('/login')}>
                Sign In
              </Button>
              <Button size="sm" onClick={handleGetStarted}>
                Get Started
                <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-32 pb-20 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="text-center">
            <div className="inline-flex items-center px-4 py-2 bg-blue-50 rounded-full mb-6">
              <Sparkles className="h-4 w-4 text-blue-600 mr-2" />
              <span className="text-sm font-medium text-blue-600">Now with AI Workflow Assistant</span>
            </div>
            
            <h1 className="text-5xl md:text-7xl font-bold text-gray-900 mb-6">
              Build AI Workflows
              <br />
              <span className="bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                Without Code
              </span>
            </h1>
            
            <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
              Create powerful data pipelines and AI automations with our visual workflow builder. 
              Connect to any LLM, database, or API. Deploy to production in minutes.
            </p>
            
            <div className="flex flex-col sm:flex-row items-center justify-center space-y-4 sm:space-y-0 sm:space-x-4">
              <Button size="lg" onClick={handleGetStarted} className="min-w-[200px]">
                Start Building Free
                <ArrowRight className="ml-2 h-5 w-5" />
              </Button>
              <Button variant="secondary" size="lg" className="min-w-[200px]">
                <Play className="mr-2 h-5 w-5" />
                Watch Demo
              </Button>
            </div>
            
            <div className="mt-8 flex items-center justify-center space-x-8 text-sm text-gray-500">
              <div className="flex items-center">
                <CheckCircle className="h-4 w-4 text-green-500 mr-1" />
                No credit card required
              </div>
              <div className="flex items-center">
                <CheckCircle className="h-4 w-4 text-green-500 mr-1" />
                Free tier available
              </div>
              <div className="flex items-center">
                <CheckCircle className="h-4 w-4 text-green-500 mr-1" />
                Deploy in 5 minutes
              </div>
            </div>
          </div>

          {/* Workflow Animation Preview */}
          <div className="mt-16 relative">
            <div className="absolute inset-0 bg-gradient-to-r from-blue-400/20 to-purple-400/20 blur-3xl" />
            <div className="relative bg-white rounded-2xl shadow-2xl p-8 border border-gray-200">
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center space-x-2">
                  <div className="w-3 h-3 rounded-full bg-red-500" />
                  <div className="w-3 h-3 rounded-full bg-yellow-500" />
                  <div className="w-3 h-3 rounded-full bg-green-500" />
                </div>
                <span className="text-sm text-gray-500">Email Automation Workflow</span>
              </div>
              
              <div className="flex items-center justify-between">
                {useCases[activeUseCase].workflow.map((node, idx) => (
                  <div key={idx} className="flex items-center">
                    <div className={`px-4 py-2 rounded-lg ${
                      idx === 0 ? 'bg-green-100 text-green-700' :
                      idx === useCases[activeUseCase].workflow.length - 1 ? 'bg-red-100 text-red-700' :
                      'bg-blue-100 text-blue-700'
                    } font-medium text-sm`}>
                      {node}
                    </div>
                    {idx < useCases[activeUseCase].workflow.length - 1 && (
                      <ChevronRight className="h-5 w-5 text-gray-400 mx-2" />
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section id="features" className="py-20 px-4 bg-gray-50">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Everything You Need for AI Automation
            </h2>
            <p className="text-xl text-gray-600">
              Powerful features to build, deploy, and scale your workflows
            </p>
          </div>
          
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, idx) => (
              <div key={idx} className="bg-white rounded-xl p-6 shadow-lg hover:shadow-xl transition-shadow">
                <div className={`w-12 h-12 rounded-lg bg-gradient-to-r ${feature.color} flex items-center justify-center text-white mb-4`}>
                  {feature.icon}
                </div>
                <h3 className="text-xl font-semibold mb-2">{feature.title}</h3>
                <p className="text-gray-600">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Use Cases */}
      <section id="use-cases" className="py-20 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Built for Every Use Case
            </h2>
            <p className="text-xl text-gray-600">
              From simple automations to complex data pipelines
            </p>
          </div>
          
          <div className="grid md:grid-cols-2 gap-8">
            {useCases.map((useCase, idx) => (
              <div key={idx} className="group bg-white rounded-xl p-8 shadow-lg hover:shadow-xl transition-all cursor-pointer"
                   onClick={() => setActiveUseCase(idx)}>
                <div className="flex items-start space-x-4">
                  <div className="w-12 h-12 rounded-lg bg-blue-100 flex items-center justify-center text-blue-600 group-hover:bg-blue-600 group-hover:text-white transition-colors">
                    {useCase.icon}
                  </div>
                  <div className="flex-1">
                    <h3 className="text-xl font-semibold mb-2">{useCase.title}</h3>
                    <p className="text-gray-600 mb-4">{useCase.description}</p>
                    <div className="flex items-center text-blue-600 font-medium">
                      View workflow
                      <ArrowRight className="ml-2 h-4 w-4 group-hover:translate-x-1 transition-transform" />
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Templates Gallery */}
      <section id="templates" className="py-20 px-4 bg-gray-50">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Start with a Template
            </h2>
            <p className="text-xl text-gray-600">
              Pre-built workflows to get you started in minutes
            </p>
          </div>
          
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {templates.map((template, idx) => (
              <div key={idx} className="bg-white rounded-lg p-6 shadow hover:shadow-lg transition-shadow cursor-pointer">
                <div className="flex items-center justify-between mb-4">
                  <span className="text-xs font-medium px-2 py-1 bg-blue-100 text-blue-700 rounded">
                    {template.category}
                  </span>
                  <span className="text-xs text-gray-500">{template.time}</span>
                </div>
                <h3 className="font-semibold mb-2">{template.name}</h3>
                <div className="flex items-center text-sm text-gray-500">
                  <Layers className="h-4 w-4 mr-1" />
                  {template.nodes} nodes
                </div>
              </div>
            ))}
          </div>
          
          <div className="text-center mt-8">
            <Button variant="secondary">
              View All Templates
              <ArrowRight className="ml-2 h-4 w-4" />
            </Button>
          </div>
        </div>
      </section>

      {/* Integrations */}
      <section className="py-20 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Connect Everything
            </h2>
            <p className="text-xl text-gray-600">
              Integrate with your favorite tools and services
            </p>
          </div>
          
          <div className="flex flex-wrap items-center justify-center gap-8">
            {integrations.map((integration, idx) => (
              <div key={idx} className="flex flex-col items-center space-y-2 p-4">
                <div className="text-4xl">{integration.logo}</div>
                <span className="text-sm font-medium text-gray-700">{integration.name}</span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Pricing */}
      <section id="pricing" className="py-20 px-4 bg-gray-50">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Simple, Transparent Pricing
            </h2>
            <p className="text-xl text-gray-600">
              Start free, scale as you grow
            </p>
          </div>
          
          <div className="grid md:grid-cols-3 gap-8 max-w-5xl mx-auto">
            {/* Free Plan */}
            <div className="bg-white rounded-xl p-8 shadow-lg">
              <h3 className="text-2xl font-bold mb-2">Free</h3>
              <p className="text-gray-600 mb-4">Perfect for getting started</p>
              <div className="text-4xl font-bold mb-6">$0<span className="text-lg font-normal text-gray-500">/month</span></div>
              <ul className="space-y-3 mb-8">
                <li className="flex items-center">
                  <CheckCircle className="h-5 w-5 text-green-500 mr-2" />
                  <span>5 workflows</span>
                </li>
                <li className="flex items-center">
                  <CheckCircle className="h-5 w-5 text-green-500 mr-2" />
                  <span>1,000 executions/month</span>
                </li>
                <li className="flex items-center">
                  <CheckCircle className="h-5 w-5 text-green-500 mr-2" />
                  <span>Community support</span>
                </li>
              </ul>
              <Button variant="secondary" className="w-full">Get Started</Button>
            </div>
            
            {/* Pro Plan */}
            <div className="bg-gradient-to-b from-blue-600 to-purple-600 rounded-xl p-8 shadow-xl text-white relative">
              <div className="absolute -top-4 left-1/2 -translate-x-1/2 px-4 py-1 bg-yellow-400 text-black text-sm font-bold rounded-full">
                POPULAR
              </div>
              <h3 className="text-2xl font-bold mb-2">Pro</h3>
              <p className="text-blue-100 mb-4">For growing teams</p>
              <div className="text-4xl font-bold mb-6">$49<span className="text-lg font-normal text-blue-100">/month</span></div>
              <ul className="space-y-3 mb-8">
                <li className="flex items-center">
                  <CheckCircle className="h-5 w-5 text-white mr-2" />
                  <span>Unlimited workflows</span>
                </li>
                <li className="flex items-center">
                  <CheckCircle className="h-5 w-5 text-white mr-2" />
                  <span>50,000 executions/month</span>
                </li>
                <li className="flex items-center">
                  <CheckCircle className="h-5 w-5 text-white mr-2" />
                  <span>Priority support</span>
                </li>
                <li className="flex items-center">
                  <CheckCircle className="h-5 w-5 text-white mr-2" />
                  <span>Advanced analytics</span>
                </li>
              </ul>
              <Button className="w-full bg-white text-blue-600 hover:bg-gray-100">Get Started</Button>
            </div>
            
            {/* Enterprise Plan */}
            <div className="bg-white rounded-xl p-8 shadow-lg">
              <h3 className="text-2xl font-bold mb-2">Enterprise</h3>
              <p className="text-gray-600 mb-4">For large organizations</p>
              <div className="text-4xl font-bold mb-6">Custom</div>
              <ul className="space-y-3 mb-8">
                <li className="flex items-center">
                  <CheckCircle className="h-5 w-5 text-green-500 mr-2" />
                  <span>Unlimited everything</span>
                </li>
                <li className="flex items-center">
                  <CheckCircle className="h-5 w-5 text-green-500 mr-2" />
                  <span>Dedicated support</span>
                </li>
                <li className="flex items-center">
                  <CheckCircle className="h-5 w-5 text-green-500 mr-2" />
                  <span>Custom integrations</span>
                </li>
                <li className="flex items-center">
                  <CheckCircle className="h-5 w-5 text-green-500 mr-2" />
                  <span>SLA guarantee</span>
                </li>
              </ul>
              <Button variant="secondary" className="w-full">Contact Sales</Button>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 px-4 bg-gradient-to-r from-blue-600 to-purple-600">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-4xl font-bold text-white mb-4">
            Ready to Transform Your Workflows?
          </h2>
          <p className="text-xl text-blue-100 mb-8">
            Join thousands of teams automating their work with AI
          </p>
          <div className="flex flex-col sm:flex-row items-center justify-center space-y-4 sm:space-y-0 sm:space-x-4">
            <Button size="lg" className="min-w-[200px] bg-white text-blue-600 hover:bg-gray-100">
              Start Building Free
              <ArrowRight className="ml-2 h-5 w-5" />
            </Button>
            <Button size="lg" variant="secondary" className="min-w-[200px] bg-transparent text-white border-white hover:bg-white/10">
              Schedule Demo
            </Button>
          </div>
          
          <div className="mt-12 flex items-center justify-center space-x-8">
            <div className="text-white">
              <div className="text-3xl font-bold">10K+</div>
              <div className="text-sm text-blue-100">Active Users</div>
            </div>
            <div className="text-white">
              <div className="text-3xl font-bold">1M+</div>
              <div className="text-sm text-blue-100">Workflows Run</div>
            </div>
            <div className="text-white">
              <div className="text-3xl font-bold">99.9%</div>
              <div className="text-sm text-blue-100">Uptime SLA</div>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-gray-300 py-12 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="grid md:grid-cols-4 gap-8">
            <div>
              <div className="flex items-center space-x-2 mb-4">
                <Workflow className="h-8 w-8 text-blue-400" />
                <span className="text-xl font-bold text-white">TaskStream</span>
              </div>
              <p className="text-sm">
                The AI workflow automation platform for modern teams
              </p>
            </div>
            
            <div>
              <h4 className="font-semibold text-white mb-4">Product</h4>
              <ul className="space-y-2 text-sm">
                <li><a href="#" className="hover:text-white transition">Features</a></li>
                <li><a href="#" className="hover:text-white transition">Templates</a></li>
                <li><a href="#" className="hover:text-white transition">Integrations</a></li>
                <li><a href="#" className="hover:text-white transition">Pricing</a></li>
              </ul>
            </div>
            
            <div>
              <h4 className="font-semibold text-white mb-4">Resources</h4>
              <ul className="space-y-2 text-sm">
                <li><a href="#" className="hover:text-white transition">Documentation</a></li>
                <li><a href="#" className="hover:text-white transition">API Reference</a></li>
                <li><a href="#" className="hover:text-white transition">Blog</a></li>
                <li><a href="#" className="hover:text-white transition">Community</a></li>
              </ul>
            </div>
            
            <div>
              <h4 className="font-semibold text-white mb-4">Company</h4>
              <ul className="space-y-2 text-sm">
                <li><a href="#" className="hover:text-white transition">About</a></li>
                <li><a href="#" className="hover:text-white transition">Careers</a></li>
                <li><a href="#" className="hover:text-white transition">Contact</a></li>
                <li><a href="#" className="hover:text-white transition">Privacy</a></li>
              </ul>
            </div>
          </div>
          
          <div className="border-t border-gray-800 mt-8 pt-8 flex flex-col md:flex-row items-center justify-between">
            <p className="text-sm">© 2024 TaskStream. All rights reserved.</p>
            <div className="flex items-center space-x-4 mt-4 md:mt-0">
              <a href="#" className="hover:text-white transition">
                <svg className="h-5 w-5" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/>
                </svg>
              </a>
              <a href="#" className="hover:text-white transition">
                <svg className="h-5 w-5" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M23.953 4.57a10 10 0 01-2.825.775 4.958 4.958 0 002.163-2.723c-.951.555-2.005.959-3.127 1.184a4.92 4.92 0 00-8.384 4.482C7.69 8.095 4.067 6.13 1.64 3.162a4.822 4.822 0 00-.666 2.475c0 1.71.87 3.213 2.188 4.096a4.904 4.904 0 01-2.228-.616v.06a4.923 4.923 0 003.946 4.827 4.996 4.996 0 01-2.212.085 4.936 4.936 0 004.604 3.417 9.867 9.867 0 01-6.102 2.105c-.39 0-.779-.023-1.17-.067a13.995 13.995 0 007.557 2.209c9.053 0 13.998-7.496 13.998-13.985 0-.21 0-.42-.015-.63A9.935 9.935 0 0024 4.59z"/>
                </svg>
              </a>
              <a href="https://github.com/jason-jz-zhu/TaskStream" className="hover:text-white transition">
                <svg className="h-5 w-5" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/>
                </svg>
              </a>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}