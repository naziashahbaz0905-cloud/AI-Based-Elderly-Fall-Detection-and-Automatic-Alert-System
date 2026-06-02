import axios from 'axios'

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
})

export const toWsUrl = (path) => {
  const url = new URL(API_BASE_URL)
  url.protocol = url.protocol === 'https:' ? 'wss:' : 'ws:'
  url.pathname = path
  return url.toString()
}

export const healthCheck = async () => {
  const { data } = await api.get('/health')
  return data
}

export const fetchStats = async () => {
  const { data } = await api.get('/stats')
  return data
}

export const fetchStatus = async () => {
  const { data } = await api.get('/status')
  return data
}

export const fetchEvents = async (params = {}) => {
  const { data } = await api.get('/events', { params })
  return data
}

export const fetchLogs = async () => {
  const { data } = await api.get('/logs')
  return data
}

export const sendTestAlert = async () => {
  const { data } = await api.post('/test-alert')
  return data
}

export const getEventsCsvUrl = (params = {}) => {
  const query = new URLSearchParams(params).toString()
  return `${API_BASE_URL}/events/export${query ? `?${query}` : ''}`
}

export default api
