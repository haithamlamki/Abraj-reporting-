const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:3000'

function getToken(): string | null {
  // TODO: Replace with cookie-based JWT after SSO implementation
  return null
}

async function parseApiError(response: Response): Promise<Error> {
  try {
    const body = await response.json()
    return new Error(body.error?.message || `API Error: ${response.status}`)
  } catch {
    return new Error(`API Error: ${response.status}`)
  }
}

export const apiClient = {
  async get<T>(url: string, params?: Record<string, string | number | undefined>): Promise<T> {
    const filteredParams = Object.fromEntries(
      Object.entries(params ?? {}).filter(([, v]) => v !== undefined)
    ) as Record<string, string>
    const queryString = new URLSearchParams(filteredParams).toString()
    const fullUrl = queryString ? `${BASE_URL}${url}?${queryString}` : `${BASE_URL}${url}`

    const response = await fetch(fullUrl, {
      headers: {
        'Content-Type': 'application/json',
        ...(getToken() ? { Authorization: `Bearer ${getToken()}` } : {}),
      },
    })
    if (!response.ok) throw await parseApiError(response)
    return response.json()
  },

  async post<T>(url: string, body?: unknown): Promise<T> {
    const response = await fetch(`${BASE_URL}${url}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...(getToken() ? { Authorization: `Bearer ${getToken()}` } : {}),
      },
      body: body ? JSON.stringify(body) : undefined,
    })
    if (!response.ok) throw await parseApiError(response)
    return response.json()
  },

  async put<T>(url: string, body: unknown): Promise<T> {
    const response = await fetch(`${BASE_URL}${url}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        ...(getToken() ? { Authorization: `Bearer ${getToken()}` } : {}),
      },
      body: JSON.stringify(body),
    })
    if (!response.ok) throw await parseApiError(response)
    return response.json()
  },

  async delete<T>(url: string): Promise<T> {
    const response = await fetch(`${BASE_URL}${url}`, {
      method: 'DELETE',
      headers: {
        'Content-Type': 'application/json',
        ...(getToken() ? { Authorization: `Bearer ${getToken()}` } : {}),
      },
    })
    if (!response.ok) throw await parseApiError(response)
    return response.json()
  },
}
