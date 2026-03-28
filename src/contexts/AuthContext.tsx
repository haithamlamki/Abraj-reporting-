import { useState, useCallback, useMemo, type ReactNode } from 'react'
import { AuthContext, type User } from './auth-context'

// Stub user for development — will be replaced with SSO in Phase 1
const STUB_USER: User = {
  id: 'dev-user-1',
  email: 'admin@abraj.internal',
  employee_id: 'EMP001',
  roles: ['admin'],
  scope_rigs: [],
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(STUB_USER)

  const login = useCallback(() => {
    // TODO: Replace with SSO redirect (Phase 1)
    setUser(STUB_USER)
  }, [])

  const logout = useCallback(() => {
    setUser(null)
  }, [])

  const value = useMemo(
    () => ({
      user,
      isAuthenticated: user !== null,
      login,
      logout,
    }),
    [user, login, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
