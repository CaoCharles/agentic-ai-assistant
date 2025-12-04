import { useState, useRef, useEffect } from 'react'
import { Send, Loader2, Brain, Zap, Eye, CheckCircle, Sparkles } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import useChatStore from '../stores/chatStore'
import { chatApi } from '../services/api'

// Inline styles
const styles = {
  container: {
    display: 'flex',
    flexDirection: 'column',
    height: '100%',
    background: 'var(--bg-primary)',
  },
  header: {
    background: 'var(--bg-secondary)',
    borderBottom: '1px solid var(--border-color)',
    padding: '20px 24px',
  },
  headerTitle: {
    fontSize: '20px',
    fontWeight: '600',
    color: 'var(--text-primary)',
    marginBottom: '4px',
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
  },
  headerSubtitle: {
    fontSize: '14px',
    color: 'var(--text-muted)',
  },
  messagesContainer: {
    flex: 1,
    overflowY: 'auto',
    padding: '24px',
    display: 'flex',
    flexDirection: 'column',
    gap: '16px',
  },
  emptyState: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    height: '100%',
    color: 'var(--text-muted)',
    textAlign: 'center',
    gap: '16px',
  },
  emptyIcon: {
    width: '80px',
    height: '80px',
    background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.2) 0%, rgba(124, 58, 237, 0.2) 100%)',
    borderRadius: '24px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: '8px',
  },
  messageRow: {
    display: 'flex',
    gap: '12px',
    animation: 'fadeIn 0.3s ease-out',
  },
  messageRowUser: {
    justifyContent: 'flex-end',
  },
  messageRowAssistant: {
    justifyContent: 'flex-start',
  },
  messageUser: {
    maxWidth: '70%',
    padding: '14px 18px',
    background: 'linear-gradient(135deg, #6366f1 0%, #7c3aed 100%)',
    borderRadius: '18px 18px 4px 18px',
    color: 'white',
    fontSize: '14px',
    lineHeight: '1.5',
    boxShadow: '0 4px 12px rgba(99, 102, 241, 0.3)',
  },
  messageAssistant: {
    maxWidth: '80%',
    padding: '16px 20px',
    background: 'var(--bg-card)',
    border: '1px solid var(--border-color)',
    borderRadius: '18px 18px 18px 4px',
    color: 'var(--text-primary)',
    fontSize: '14px',
    lineHeight: '1.6',
  },
  stepsContainer: {
    display: 'flex',
    flexDirection: 'column',
    gap: '10px',
    marginBottom: '12px',
  },
  step: {
    padding: '12px 14px',
    borderRadius: '10px',
    fontSize: '13px',
  },
  stepHeader: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    marginBottom: '6px',
    fontWeight: '600',
    textTransform: 'capitalize',
  },
  stepBadge: {
    fontSize: '11px',
    padding: '2px 8px',
    borderRadius: '4px',
    background: 'rgba(255,255,255,0.1)',
  },
  stepContent: {
    color: 'var(--text-secondary)',
    whiteSpace: 'pre-wrap',
  },
  inputContainer: {
    background: 'var(--bg-secondary)',
    borderTop: '1px solid var(--border-color)',
    padding: '20px 24px',
  },
  inputWrapper: {
    display: 'flex',
    gap: '12px',
    maxWidth: '900px',
    margin: '0 auto',
  },
  input: {
    flex: 1,
    padding: '14px 18px',
    background: 'var(--bg-tertiary)',
    border: '1px solid var(--border-color)',
    borderRadius: '12px',
    color: 'var(--text-primary)',
    fontSize: '14px',
    outline: 'none',
    transition: 'all 0.2s ease',
  },
  sendButton: {
    width: '50px',
    height: '50px',
    background: 'linear-gradient(135deg, #6366f1 0%, #7c3aed 100%)',
    border: 'none',
    borderRadius: '12px',
    color: 'white',
    cursor: 'pointer',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    transition: 'all 0.2s ease',
    boxShadow: '0 4px 12px rgba(99, 102, 241, 0.3)',
  },
  sendButtonDisabled: {
    opacity: 0.5,
    cursor: 'not-allowed',
    boxShadow: 'none',
  },
  typingIndicator: {
    padding: '16px 20px',
  },
}

const stepStyles = {
  thought: {
    background: 'rgba(168, 85, 247, 0.1)',
    border: '1px solid rgba(168, 85, 247, 0.2)',
    color: '#c084fc',
  },
  action: {
    background: 'rgba(59, 130, 246, 0.1)',
    border: '1px solid rgba(59, 130, 246, 0.2)',
    color: '#60a5fa',
  },
  observation: {
    background: 'rgba(34, 197, 94, 0.1)',
    border: '1px solid rgba(34, 197, 94, 0.2)',
    color: '#4ade80',
  },
  final_answer: {
    background: 'rgba(236, 72, 153, 0.1)',
    border: '1px solid rgba(236, 72, 153, 0.2)',
    color: '#f472b6',
  },
}

const stepIcons = {
  thought: Brain,
  action: Zap,
  observation: Eye,
  final_answer: CheckCircle,
}

function ReActStep({ step }) {
  const Icon = stepIcons[step.step_type] || Brain
  const stepStyle = stepStyles[step.step_type] || stepStyles.thought

  return (
    <div style={{ ...styles.step, ...stepStyle }}>
      <div style={styles.stepHeader}>
        <Icon size={16} />
        <span>{step.step_type.replace('_', ' ')}</span>
        {step.action_name && (
          <span style={styles.stepBadge}>{step.action_name}</span>
        )}
      </div>
      <p style={styles.stepContent}>{step.content}</p>
    </div>
  )
}

function Message({ message }) {
  const isUser = message.role === 'user'

  return (
    <div style={{ ...styles.messageRow, ...(isUser ? styles.messageRowUser : styles.messageRowAssistant) }}>
      <div style={isUser ? styles.messageUser : styles.messageAssistant}>
        {isUser ? (
          <p>{message.content}</p>
        ) : (
          <div>
            {message.steps && message.steps.length > 0 && (
              <div style={styles.stepsContainer}>
                {message.steps.map((step, index) => (
                  <ReActStep key={index} step={step} />
                ))}
              </div>
            )}
            {message.content && (
              <div className="prose-dark">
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
  const [inputFocused, setInputFocused] = useState(false)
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

    addMessage({ role: 'user', content: userMessage })
    setLoading(true)

    try {
      const response = await chatApi.sendMessage(userMessage)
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
    <div style={styles.container}>
      {/* Header */}
      <header style={styles.header}>
        <h2 style={styles.headerTitle}>
          <Sparkles size={22} color="#6366f1" />
          Chat with AI
        </h2>
        <p style={styles.headerSubtitle}>
          Ask me anything - I'll think step by step using ReAct reasoning
        </p>
      </header>

      {/* Messages */}
      <div style={styles.messagesContainer}>
        {messages.length === 0 && (
          <div style={styles.emptyState}>
            <div style={styles.emptyIcon}>
              <Brain size={36} color="#6366f1" />
            </div>
            <div>
              <p style={{ fontSize: '18px', color: 'var(--text-primary)', marginBottom: '8px' }}>
                Start a conversation
              </p>
              <p style={{ fontSize: '14px' }}>
                Try asking about weather, calculations, or setting reminders
              </p>
            </div>
          </div>
        )}

        {messages.map((message) => (
          <Message key={message.id} message={message} />
        ))}

        {isLoading && (
          <div style={{ ...styles.messageRow, ...styles.messageRowAssistant }}>
            <div style={{ ...styles.messageAssistant, ...styles.typingIndicator }}>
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
      <form onSubmit={handleSubmit} style={styles.inputContainer}>
        <div style={styles.inputWrapper}>
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onFocus={() => setInputFocused(true)}
            onBlur={() => setInputFocused(false)}
            placeholder="Type your message..."
            style={{
              ...styles.input,
              borderColor: inputFocused ? 'var(--accent-primary)' : 'var(--border-color)',
              boxShadow: inputFocused ? '0 0 0 3px var(--accent-glow)' : 'none',
            }}
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={!input.trim() || isLoading}
            style={{
              ...styles.sendButton,
              ...(!input.trim() || isLoading ? styles.sendButtonDisabled : {}),
            }}
          >
            {isLoading ? (
              <Loader2 size={20} className="animate-spin" style={{ animation: 'spin 1s linear infinite' }} />
            ) : (
              <Send size={20} />
            )}
          </button>
        </div>
      </form>
    </div>
  )
}

export default ChatPage
