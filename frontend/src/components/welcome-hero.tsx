'use client'

import { useState } from 'react'
import { LoginForm } from './auth/login-form'
import { RegisterForm } from './auth/register-form'
import { Button } from './ui/button'

export function WelcomeHero() {
  const [showLogin, setShowLogin] = useState(true)

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-primary-100">
      <div className="container mx-auto px-4 py-16">
        <div className="max-w-6xl mx-auto">
          {/* Hero Section */}
          <div className="text-center mb-16">
            <h1 className="text-5xl font-bold text-gray-900 mb-6">
              Build Powerful AI Workflows
            </h1>
            <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
              Create node-based AI workflows with local LLMs (Ollama) or cloud APIs. 
              Automate email processing, content generation, and complex AI workflows with a visual editor.
            </p>
            
            {/* Feature highlights */}
            <div className="grid md:grid-cols-3 gap-8 mb-12">
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mb-4 mx-auto">
                  <svg className="w-6 h-6 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                </div>
                <h3 className="text-lg font-semibold mb-2">Visual Workflow Editor</h3>
                <p className="text-gray-600">Drag and drop nodes to create complex AI workflows with React Flow</p>
              </div>
              
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center mb-4 mx-auto">
                  <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                  </svg>
                </div>
                <h3 className="text-lg font-semibold mb-2">Local & Cloud LLMs</h3>
                <p className="text-gray-600">Use Ollama for local models or connect to OpenAI, Anthropic, Mistral</p>
              </div>
              
              <div className="bg-white p-6 rounded-lg shadow-sm">
                <div className="w-12 h-12 bg-purple-100 rounded-lg flex items-center justify-center mb-4 mx-auto">
                  <svg className="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                  </svg>
                </div>
                <h3 className="text-lg font-semibold mb-2">Production Ready</h3>
                <p className="text-gray-600">Deploy on AWS with Terraform, monitor with OpenTelemetry</p>
              </div>
            </div>
          </div>

          {/* Auth Forms */}
          <div className="max-w-md mx-auto bg-white rounded-lg shadow-lg p-8">
            <div className="flex space-x-1 mb-6">
              <Button
                variant={showLogin ? 'primary' : 'secondary'}
                onClick={() => setShowLogin(true)}
                className="flex-1"
              >
                Sign In
              </Button>
              <Button
                variant={!showLogin ? 'primary' : 'secondary'}
                onClick={() => setShowLogin(false)}
                className="flex-1"
              >
                Sign Up
              </Button>
            </div>
            
            {showLogin ? <LoginForm /> : <RegisterForm />}
          </div>

          {/* Demo Info */}
          <div className="mt-12 text-center">
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 max-w-md mx-auto">
              <p className="text-sm text-blue-800">
                <strong>Demo Account:</strong><br />
                Email: demo@aiworkflow.com<br />
                Password: demo123456
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}