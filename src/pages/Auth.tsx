import { useAuth } from '@/hooks/useAuth'
import { Navigate } from 'react-router-dom'

export function AuthPage() {
  const { isAuthenticated, login } = useAuth()

  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="bg-white p-8 rounded-lg border border-gray-200 w-full max-w-sm text-center">
        <h1 className="text-xl font-semibold text-gray-900 mb-2">Abraj Insight Engine</h1>
        <p className="text-sm text-gray-500 mb-6">Sign in to continue</p>
        <button
          onClick={login}
          className="w-full bg-blue-600 text-white py-2 px-4 rounded-md text-sm font-medium hover:bg-blue-700"
        >
          Sign in with SSO
        </button>
      </div>
    </div>
  )
}
