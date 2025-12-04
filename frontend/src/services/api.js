import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Chat API
export const chatApi = {
  sendMessage: async (message) => {
    const response = await api.post('/chat/', { message })
    return response.data
  },
}

// Agents API
export const agentsApi = {
  list: async () => {
    const response = await api.get('/agents/')
    return response.data
  },

  get: async (agentId) => {
    const response = await api.get(`/agents/${agentId}`)
    return response.data
  },

  create: async (agentData) => {
    const response = await api.post('/agents/', agentData)
    return response.data
  },

  update: async (agentId, agentData) => {
    const response = await api.put(`/agents/${agentId}`, agentData)
    return response.data
  },

  delete: async (agentId) => {
    const response = await api.delete(`/agents/${agentId}`)
    return response.data
  },

  test: async (agentId, inputData) => {
    const response = await api.post(`/agents/${agentId}/test`, inputData)
    return response.data
  },
}

// Scheduler API
export const schedulerApi = {
  list: async () => {
    const response = await api.get('/scheduler/')
    return response.data
  },

  get: async (scheduleId) => {
    const response = await api.get(`/scheduler/${scheduleId}`)
    return response.data
  },

  create: async (scheduleData) => {
    const response = await api.post('/scheduler/', scheduleData)
    return response.data
  },

  delete: async (scheduleId) => {
    const response = await api.delete(`/scheduler/${scheduleId}`)
    return response.data
  },

  toggle: async (scheduleId) => {
    const response = await api.post(`/scheduler/${scheduleId}/toggle`)
    return response.data
  },

  runNow: async (scheduleId) => {
    const response = await api.post(`/scheduler/${scheduleId}/run`)
    return response.data
  },
}

export default api
