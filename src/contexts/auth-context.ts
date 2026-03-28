import { createContext } from 'react'

export interface User {
  id: string
  email: string
  employee_id: string
  roles: string[]
  scope_rigs: string[]
}

export interface AuthContextValue {
  user: User | null
  isAuthenticated: boolean
  login: () => void
  logout: () => void
}

export const AuthContext = createContext<AuthContextValue | undefined>(undefined)
