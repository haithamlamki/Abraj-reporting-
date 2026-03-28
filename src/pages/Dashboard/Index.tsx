export function DashboardIndex() {
  return (
    <div className="p-8">
      <h2 className="text-2xl font-semibold text-gray-900 mb-2">Dashboard</h2>
      <p className="text-gray-600">Welcome to Abraj Insight Engine</p>
      <div className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <p className="text-sm text-gray-500">Active Rigs</p>
          <p className="text-3xl font-semibold text-gray-900 mt-1">—</p>
        </div>
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <p className="text-sm text-gray-500">Monthly Revenue</p>
          <p className="text-3xl font-semibold text-gray-900 mt-1">—</p>
        </div>
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <p className="text-sm text-gray-500">Utilization Rate</p>
          <p className="text-3xl font-semibold text-gray-900 mt-1">—</p>
        </div>
      </div>
    </div>
  )
}
