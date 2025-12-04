import { useState, useRef, useEffect } from 'react'
import { Send, Loader2, Brain, Zap, Eye, CheckCircle } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import useChatStore from '../stores/chatStore'
import { chatApi } from '../services/api'
import clsx from 'clsx'

const stepIcons = {
  thought: Brain,
  action: Zap,
  observation: Eye,
  final_answer: CheckCircle,
}

const stepColors = {
  thought: 'text-purple-500 bg-purple-50 border-purple-200',
  action: 'text-blue-500 bg-blue-50 border-blue-200',
  observation: 'text-green-500 bg-green-50 border-green-200',
  final_answer: 'text-emerald-500 bg-emerald-50 border-emerald-200',
}

function ReActStep({ step }) {
  const Icon = stepIcons[step.step_type] || Brain
  const colorClass = stepColors[step.step_type] || stepColors.thought

  return (
    <div className={clsx('p-3 rounded-lg border text-sm', colorClass)}>
      <div className="flex items-center gap-2 mb-1 font-medium">
        <Icon className="w-4 h-4" />
        <span className="capitalize">{step.step_type.replace('_', ' ')}</span>
        {step.action_name && (
          <span className="text-xs bg-white/50 px-2 py-0.5 rounded">
            {step.action_name}
          </span>
        )}
      </div>
      <p className="text-gray-700 whitespace-pre-wrap">{step.content}</p>
    </div>
  )
}

function Message({ message }) {
  const isUser = message.role === 'user'

  return (
    <div className={clsx('flex', isUser ? 'justify-end' : 'justify-start')}>
      <div
        className={clsx(
          'max-w-[80%] p-4',
          isUser ? 'message-user' : 'message-assistant'
        )}
      >
        {isUser ? (
          <p>{message.content}</p>
        ) : (
          <div className="space-y-3">
            {message.steps && message.steps.length > 0 && (
              <div className="space-y-2">
                {message.steps.map((step, index) => (
                  <ReActStep key={index} step={step} />
                ))}
              </div>
            )}
            {message.content && (
              <div className="prose prose-sm max-w-none">
                <ReactMarkdown>{message.content}</ReactMarkdown>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

function ChatPage() {
  const [input, setInput] = useState('')
  const messagesEndRef = useRef(null)
  const { messages, isLoading, addMessage, setLoading } = useChatStore()

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!input.trim() || isLoading) return

    const userMessage = input.trim()
    setInput('')

    // Add user message
    addMessage({ role: 'user', content: userMessage })
    setLoading(true)

    try {
      const response = await chatApi.sendMessage(userMessage)

      // Add assistant message with ReAct steps
      addMessage({
        role: 'assistant',
        content: response.answer,
        steps: response.steps,
      })
    } catch (error) {
      console.error('Chat error:', error)
      addMessage({
        role: 'assistant',
        content: 'Sorry, an error occurred while processing your request.',
      })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-6 py-4">
        <h2 className="text-lg font-semibold text-gray-800">Chat</h2>
        <p className="text-sm text-gray-500">
          Ask me anything - I'll think step by step using ReAct reasoning
        </p>
      </header>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        {messages.length === 0 && (
          <div className="text-center text-gray-500 mt-20">
            <Brain className="w-16 h-16 mx-auto mb-4 text-gray-300" />
            <p className="text-lg">Start a conversation</p>
            <p className="text-sm">
              Try asking about weather, calculations, or setting reminders
            </p>
          </div>
        )}

        {messages.map((message) => (
          <Message key={message.id} message={message} />
        ))}

        {isLoading && (
          <div className="flex justify-start">
            <div className="message-assistant p-4">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <form
        onSubmit={handleSubmit}
        className="bg-white border-t border-gray-200 p-4"
      >
        <div className="flex gap-3 max-w-4xl mx-auto">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Type your message..."
            className="flex-1 px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={!input.trim() || isLoading}
            className="px-6 py-3 bg-primary-500 text-white rounded-xl hover:bg-primary-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {isLoading ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <Send className="w-5 h-5" />
            )}
          </button>
        </div>
      </form>
    </div>
  )
}

export default ChatPage
