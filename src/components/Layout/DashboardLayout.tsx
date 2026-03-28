import { Outlet, Link, useLocation } from 'react-router-dom'
import { useAuth } from '@/hooks/useAuth'

const NAV_ITEMS = [
  { path: '/dashboard', label: 'Dashboard' },
  { path: '/rig-financials', label: 'Rig Financials' },
  { path: '/rig-consumption', label: 'Rig Consumption' },
  { path: '/rig-performance', label: 'Rig Performance' },
  { path: '/admin', label: 'Admin' },
] as const

export function DashboardLayout() {
  const { user, logout } = useAuth()
  const location = useLocation()

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <aside className="w-64 bg-white border-r border-gray-200 flex flex-col">
        <div className="p-4 border-b border-gray-200">
          <h1 className="text-lg font-semibold text-gray-900">Abraj Insight Engine</h1>
          <p className="text-xs text-gray-500 mt-1">Oil & Gas BI Platform</p>
        </div>

        <nav className="flex-1 p-2">
          {NAV_ITEMS.map((item) => {
            const isActive = location.pathname.startsWith(item.path)
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`block px-3 py-2 rounded-md text-sm mb-0.5 ${
                  isActive
                    ? 'bg-blue-50 text-blue-700 font-medium'
                    : 'text-gray-700 hover:bg-gray-100'
                }`}
              >
                {item.label}
              </Link>
            )
          })}
        </nav>

        <div className="p-4 border-t border-gray-200">
          <p className="text-sm text-gray-600 truncate">{user?.email}</p>
          <button
            onClick={logout}
            className="text-xs text-gray-500 hover:text-gray-700 mt-1"
          >
            Sign out
          </button>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-auto">
        <Outlet />
      </main>
    </div>
  )
}
