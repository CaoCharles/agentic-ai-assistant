import { create } from 'zustand'

const useChatStore = create((set, get) => ({
  messages: [],
  isLoading: false,
  currentSteps: [],
  error: null,

  addMessage: (message) =>
    set((state) => ({
      messages: [...state.messages, { ...message, id: Date.now() }],
    })),

  setLoading: (isLoading) => set({ isLoading }),

  addStep: (step) =>
    set((state) => ({
      currentSteps: [...state.currentSteps, step],
    })),

  clearSteps: () => set({ currentSteps: [] }),

  setError: (error) => set({ error }),

  clearError: () => set({ error: null }),

  clearMessages: () => set({ messages: [], currentSteps: [] }),
}))

export default useChatStore
