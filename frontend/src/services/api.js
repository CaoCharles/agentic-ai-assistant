import axios from 'axios'

// Create axios instance with default config
const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 second timeout
})

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`[API] ${config.method?.toUpperCase()} ${config.url}`)
    return config
  },
  (error) => {
    console.error('[API] Request error:', error)
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    const message = error.response?.data?.detail || error.message || 'An error occurred'
    console.error('[API] Response error:', message)

    // You could add toast notifications here
    // toast.error(message)

    return Promise.reject(new Error(message))
  }
)

// ============================================
// Chat API
// ============================================
export const chatApi = {
  /**
   * Send a chat message and get AI response
   * @param {string} message - User message
   * @returns {Promise<{answer: string, steps: Array}>}
   */
  sendMessage: async (message) => {
    const response = await api.post('/chat/', { message })
    return response.data
  },

  /**
   * Send a chat message with streaming response
   * @param {string} message - User message
   * @param {function} onChunk - Callback for each streamed chunk
   */
  sendMessageStream: async (message, onChunk) => {
    const response = await fetch('/api/chat/stream', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message }),
    })

    const reader = response.body.getReader()
    const decoder = new TextDecoder()

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      const chunk = decoder.decode(value)
      onChunk(chunk)
    }
  },
}

// ============================================
// Agents API
// ============================================
export const agentsApi = {
  /**
   * List all available agents
   * @returns {Promise<Array<{id: string, name: string, description: string, type: string}>>}
   */
  list: async () => {
    const response = await api.get('/agents/')
    return response.data
  },

  /**
   * Get a specific agent by ID
   * @param {string} agentId - Agent ID
   * @returns {Promise<Object>}
   */
  get: async (agentId) => {
    const response = await api.get(`/agents/${agentId}`)
    return response.data
  },

  /**
   * Create a new custom agent
   * @param {Object} agentData - Agent configuration
   * @param {string} agentData.name - Agent name
   * @param {string} agentData.description - Agent description
   * @param {string} agentData.prompt_template - Prompt template
   * @returns {Promise<Object>}
   */
  create: async (agentData) => {
    const response = await api.post('/agents/', agentData)
    return response.data
  },

  /**
   * Update an existing agent
   * @param {string} agentId - Agent ID
   * @param {Object} agentData - Updated agent configuration
   * @returns {Promise<Object>}
   */
  update: async (agentId, agentData) => {
    const response = await api.put(`/agents/${agentId}`, agentData)
    return response.data
  },

  /**
   * Delete an agent
   * @param {string} agentId - Agent ID to delete
   * @returns {Promise<Object>}
   */
  delete: async (agentId) => {
    const response = await api.delete(`/agents/${agentId}`)
    return response.data
  },

  /**
   * Test an agent with input data
   * @param {string} agentId - Agent ID to test
   * @param {Object} inputData - Test input data
   * @returns {Promise<Object>} - Agent execution result
   */
  test: async (agentId, inputData) => {
    const response = await api.post(`/agents/${agentId}/test`, inputData)
    return response.data
  },

  /**
   * Get the input schema for an agent
   * @param {string} agentId - Agent ID
   * @returns {Promise<Object>} - JSON Schema for agent input
   */
  getSchema: async (agentId) => {
    const response = await api.get(`/agents/${agentId}/schema`)
    return response.data
  },
}

// ============================================
// Scheduler API
// ============================================
export const schedulerApi = {
  /**
   * List all scheduled tasks
   * @returns {Promise<Array>}
   */
  list: async () => {
    const response = await api.get('/scheduler/')
    return response.data
  },

  /**
   * Get a specific schedule by ID
   * @param {string} scheduleId - Schedule ID
   * @returns {Promise<Object>}
   */
  get: async (scheduleId) => {
    const response = await api.get(`/scheduler/${scheduleId}`)
    return response.data
  },

  /**
   * Create a new schedule
   * @param {Object} scheduleData - Schedule configuration
   * @param {string} scheduleData.name - Schedule name
   * @param {string} scheduleData.agent_id - Agent to execute
   * @param {string} scheduleData.schedule_type - Type: 'interval', 'cron', or 'date'
   * @param {Object} scheduleData.schedule_config - Type-specific configuration
   * @param {Object} scheduleData.input_data - Input data for agent
   * @returns {Promise<Object>}
   */
  create: async (scheduleData) => {
    const response = await api.post('/scheduler/', scheduleData)
    return response.data
  },

  /**
   * Update an existing schedule
   * @param {string} scheduleId - Schedule ID
   * @param {Object} scheduleData - Updated schedule configuration
   * @returns {Promise<Object>}
   */
  update: async (scheduleId, scheduleData) => {
    const response = await api.put(`/scheduler/${scheduleId}`, scheduleData)
    return response.data
  },

  /**
   * Delete a schedule
   * @param {string} scheduleId - Schedule ID to delete
   * @returns {Promise<Object>}
   */
  delete: async (scheduleId) => {
    const response = await api.delete(`/scheduler/${scheduleId}`)
    return response.data
  },

  /**
   * Toggle schedule enabled/disabled state
   * @param {string} scheduleId - Schedule ID
   * @returns {Promise<Object>}
   */
  toggle: async (scheduleId) => {
    const response = await api.post(`/scheduler/${scheduleId}/toggle`)
    return response.data
  },

  /**
   * Execute a schedule immediately
   * @param {string} scheduleId - Schedule ID
   * @returns {Promise<Object>}
   */
  runNow: async (scheduleId) => {
    const response = await api.post(`/scheduler/${scheduleId}/run`)
    return response.data
  },

  /**
   * Get execution history for a schedule
   * @param {string} scheduleId - Schedule ID
   * @param {number} limit - Max number of records
   * @returns {Promise<Array>}
   */
  getHistory: async (scheduleId, limit = 10) => {
    const response = await api.get(`/scheduler/${scheduleId}/history`, {
      params: { limit },
    })
    return response.data
  },
}

// ============================================
// Health API
// ============================================
export const healthApi = {
  /**
   * Check API health status
   * @returns {Promise<{status: string, version: string}>}
   */
  check: async () => {
    const response = await api.get('/health')
    return response.data
  },
}

export default api
