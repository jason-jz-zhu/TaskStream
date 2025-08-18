'use client'

import { useRouter } from 'next/navigation'

export default function NewWorkflowPage() {
  const router = useRouter()
  
  // For demo, just redirect to a sample workflow
  router.push('/workflows/1')
  
  return null
}