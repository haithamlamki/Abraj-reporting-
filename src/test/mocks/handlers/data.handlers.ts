import { http, HttpResponse } from 'msw'

const BASE_URL = 'http://localhost:3000'

export const dataHandlers = [
  http.get(`${BASE_URL}/api/v1/data/:table`, () => {
    return HttpResponse.json({
      data: [],
      meta: { total: 0, page: 1, per_page: 50, total_pages: 0 },
    })
  }),
]
