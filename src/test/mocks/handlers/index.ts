import { authHandlers } from './auth.handlers'
import { dataHandlers } from './data.handlers'

export const handlers = [...authHandlers, ...dataHandlers]
