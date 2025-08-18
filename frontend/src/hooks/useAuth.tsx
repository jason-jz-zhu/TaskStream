'use client'

import { createContext, useContext, useEffect, useState, ReactNode } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { authApi } from '@/lib/api'
import { User, Organization, ApiError } from '@/types'
import toast from 'react-hot-toast'

interface AuthContextType {
  user: User | null
  organizations: Organization[]
  currentOrganization: Organization | null
  isLoading: boolean
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  register: (data: RegisterData) => Promise<void>
  logout: () => Promise<void>
  setCurrentOrganization: (org: Organization) => void
}

interface RegisterData {
  email: string
  password: string
  name: string
  organization_name: string
}

interface AuthData {
  user: User
  organizations: Organization[]
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [currentOrganization, setCurrentOrganizationState] = useState<Organization | null>(null)
  const queryClient = useQueryClient()

  // Fetch current user and organizations
  const {
    data: authData,
    isLoading,
    error,
  } = useQuery<AuthData>({
    queryKey: ['auth', 'me'],
    queryFn: async () => {
      const response = await authApi.me()
      return response.data
    },
    retry: false,
    refetchOnWindowFocus: false,
  })

  const user = authData?.user || null
  const organizations = authData?.organizations || []
  const isAuthenticated = !!user

  // Set current organization from localStorage or first organization
  useEffect(() => {
    if (organizations.length > 0 && !currentOrganization) {
      const savedOrgId = localStorage.getItem('currentOrganizationId')
      const savedOrg = savedOrgId 
        ? organizations.find(org => org.id === parseInt(savedOrgId))
        : null
      
      setCurrentOrganizationState(savedOrg || organizations[0])
    }
  }, [organizations, currentOrganization])

  // Login mutation
  const loginMutation = useMutation({
    mutationFn: async ({ email, password }: { email: string; password: string }) => {
      const response = await authApi.login(email, password)
      return response.data
    },
    onSuccess: (data) => {
      queryClient.setQueryData(['auth', 'me'], data)
      toast.success('Logged in successfully')
    },
    onError: (error: ApiError) => {
      toast.error(error.message || 'Login failed')
    },
  })

  // Register mutation
  const registerMutation = useMutation({
    mutationFn: async (data: RegisterData) => {
      const response = await authApi.register(data)
      return response.data
    },
    onSuccess: () => {
      toast.success('Account created successfully! Please log in.')
    },
    onError: (error: ApiError) => {
      toast.error(error.message || 'Registration failed')
    },
  })

  // Logout mutation
  const logoutMutation = useMutation({
    mutationFn: async () => {
      await authApi.logout()
    },
    onSuccess: () => {
      queryClient.clear()
      setCurrentOrganizationState(null)
      localStorage.removeItem('currentOrganizationId')
      toast.success('Logged out successfully')
    },
    onError: (error: ApiError) => {
      toast.error(error.message || 'Logout failed')
    },
  })

  const login = async (email: string, password: string) => {
    await loginMutation.mutateAsync({ email, password })
  }

  const register = async (data: RegisterData) => {
    await registerMutation.mutateAsync(data)
  }

  const logout = async () => {
    await logoutMutation.mutateAsync()
  }

  const setCurrentOrganization = (org: Organization) => {
    setCurrentOrganizationState(org)
    localStorage.setItem('currentOrganizationId', org.id.toString())
  }

  const value: AuthContextType = {
    user,
    organizations,
    currentOrganization,
    isLoading,
    isAuthenticated,
    login,
    register,
    logout,
    setCurrentOrganization,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}