import { describe, it, expect } from 'vitest'
import { http, HttpResponse } from 'msw'
import { server } from '../test/mocks/server'
import { apiClient } from './apiClient'

const BASE_URL = 'http://localhost:3000'

describe('apiClient', () => {
  describe('get', () => {
    it('fetches data from a URL', async () => {
      server.use(
        http.get(`${BASE_URL}/api/v1/test`, () => {
          return HttpResponse.json({ data: [{ id: 1, name: 'Rig Alpha' }] })
        }),
      )

      const result = await apiClient.get<{ data: { id: number; name: string }[] }>(
        '/api/v1/test',
      )
      expect(result.data).toHaveLength(1)
      expect(result.data[0].name).toBe('Rig Alpha')
    })

    it('appends query params', async () => {
      server.use(
        http.get(`${BASE_URL}/api/v1/data/revenue`, ({ request }) => {
          const url = new URL(request.url)
          const rigId = url.searchParams.get('rig_id')
          return HttpResponse.json({ data: [], rig_id: rigId })
        }),
      )

      const result = await apiClient.get<{ data: unknown[]; rig_id: string }>(
        '/api/v1/data/revenue',
        { rig_id: 'RIG-001' },
      )
      expect(result.rig_id).toBe('RIG-001')
    })

    it('filters out undefined params', async () => {
      server.use(
        http.get(`${BASE_URL}/api/v1/data/test`, ({ request }) => {
          const url = new URL(request.url)
          return HttpResponse.json({ params: url.search })
        }),
      )

      const result = await apiClient.get<{ params: string }>(
        '/api/v1/data/test',
        { year: '2026', quarter: undefined },
      )
      expect(result.params).toBe('?year=2026')
    })
  })

  describe('post', () => {
    it('sends body and receives response', async () => {
      server.use(
        http.post(`${BASE_URL}/api/v1/data/time_logs`, async ({ request }) => {
          const body = await request.json() as Record<string, unknown>
          return HttpResponse.json({ data: { id: 'new-1', ...body } }, { status: 201 })
        }),
      )

      const result = await apiClient.post<{ data: { id: string; rig_id: string } }>(
        '/api/v1/data/time_logs',
        { rig_id: 'RIG-002' },
      )
      expect(result.data.id).toBe('new-1')
      expect(result.data.rig_id).toBe('RIG-002')
    })
  })

  describe('error handling', () => {
    it('throws on non-ok response with API error message', async () => {
      server.use(
        http.get(`${BASE_URL}/api/v1/data/forbidden`, () => {
          return HttpResponse.json(
            { error: { code: 'FORBIDDEN', message: 'Access denied' } },
            { status: 403 },
          )
        }),
      )

      await expect(
        apiClient.get('/api/v1/data/forbidden'),
      ).rejects.toThrow('Access denied')
    })

    it('throws generic error when response body is not JSON', async () => {
      server.use(
        http.get(`${BASE_URL}/api/v1/data/broken`, () => {
          return new HttpResponse('Internal Server Error', { status: 500 })
        }),
      )

      await expect(
        apiClient.get('/api/v1/data/broken'),
      ).rejects.toThrow('API Error: 500')
    })
  })
})
