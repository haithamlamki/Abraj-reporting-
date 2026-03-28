import { http, HttpResponse } from 'msw'

const BASE_URL = 'http://localhost:3000'

export const authHandlers = [
  http.get(`${BASE_URL}/api/v1/auth/me`, () => {
    return HttpResponse.json({
      data: {
        id: 'test-user-id',
        email: 'test@abraj.com',
        employee_id: 'EMP001',
        roles: ['admin'],
        scope_rigs: [],
      },
    })
  }),
]
