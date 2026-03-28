export interface ApiResponse<T> {
  data: T
  meta?: PaginationMeta
}

export interface PaginationMeta {
  total: number
  page: number
  per_page: number
  total_pages: number
}

export interface ApiError {
  error: {
    code: string
    message: string
    details?: Record<string, unknown>
  }
}

export interface User {
  id: string
  email: string
  employee_id: string
  roles: UserRole[]
  scope_rigs: number[]
}

export type UserRole = 'admin' | 'analyst' | 'field_supervisor' | 'viewer'
