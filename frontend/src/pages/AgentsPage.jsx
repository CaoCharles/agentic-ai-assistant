import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import {
  Plus,
  Bot,
  Trash2,
  Play,
  X,
  Loader2,
  Cloud,
  Calculator,
  Bell,
  Search,
  FileText,
  Sparkles,
  Wrench,
} from 'lucide-react'
import { agentsApi } from '../services/api'

// Inline styles
const styles = {
  container: {
    height: '100%',
    overflowY: 'auto',
    background: 'var(--bg-primary)',
  },
  header: {
    background: 'var(--bg-secondary)',
    borderBottom: '1px solid var(--border-color)',
    padding: '20px 24px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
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
  content: {
    padding: '24px',
  },
  grid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))',
    gap: '20px',
  },
  card: {
    background: 'var(--bg-card)',
    border: '1px solid var(--border-color)',
    borderRadius: '16px',
    padding: '20px',
    transition: 'all 0.2s ease',
  },
  cardHeader: {
    display: 'flex',
    alignItems: 'flex-start',
    justifyContent: 'space-between',
    marginBottom: '12px',
  },
  cardIcon: {
    width: '48px',
    height: '48px',
    borderRadius: '12px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
  },
  cardTitle: {
    fontSize: '16px',
    fontWeight: '600',
    color: 'var(--text-primary)',
    marginBottom: '4px',
  },
  badge: {
    fontSize: '11px',
    padding: '3px 8px',
    borderRadius: '6px',
    fontWeight: '500',
  },
  badgeBuiltin: {
    background: 'rgba(99, 102, 241, 0.15)',
    color: '#a5b4fc',
    border: '1px solid rgba(99, 102, 241, 0.3)',
  },
  badgeCustom: {
    background: 'rgba(236, 72, 153, 0.15)',
    color: '#f472b6',
    border: '1px solid rgba(236, 72, 153, 0.3)',
  },
  cardDescription: {
    fontSize: '13px',
    color: 'var(--text-secondary)',
    marginBottom: '16px',
    lineHeight: '1.5',
  },
  cardActions: {
    display: 'flex',
    gap: '8px',
  },
  actionButton: {
    display: 'flex',
    alignItems: 'center',
    gap: '6px',
    padding: '8px 14px',
    borderRadius: '8px',
    fontSize: '13px',
    fontWeight: '500',
    border: 'none',
    cursor: 'pointer',
    transition: 'all 0.2s ease',
  },
  testButton: {
    background: 'rgba(99, 102, 241, 0.15)',
    color: '#a5b4fc',
  },
  deleteButton: {
    background: 'rgba(239, 68, 68, 0.15)',
    color: '#f87171',
  },
  createButton: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    padding: '10px 20px',
    background: 'linear-gradient(135deg, #6366f1 0%, #7c3aed 100%)',
    border: 'none',
    borderRadius: '10px',
    color: 'white',
    fontSize: '14px',
    fontWeight: '500',
    cursor: 'pointer',
    transition: 'all 0.2s ease',
    boxShadow: '0 4px 12px rgba(99, 102, 241, 0.3)',
  },
  loader: {
    display: 'flex',
    justifyContent: 'center',
    padding: '48px',
  },
  // Modal styles
  modalOverlay: {
    position: 'fixed',
    inset: 0,
    background: 'rgba(0, 0, 0, 0.7)',
    backdropFilter: 'blur(4px)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    zIndex: 50,
  },
  modal: {
    background: 'var(--bg-secondary)',
    border: '1px solid var(--border-color)',
    borderRadius: '20px',
    width: '100%',
    maxWidth: '480px',
    margin: '16px',
    padding: '24px',
    animation: 'fadeIn 0.2s ease-out',
  },
  modalHeader: {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: '20px',
  },
  modalTitle: {
    fontSize: '18px',
    fontWeight: '600',
    color: 'var(--text-primary)',
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
  },
  closeButton: {
    background: 'transparent',
    border: 'none',
    color: 'var(--text-muted)',
    cursor: 'pointer',
    padding: '8px',
    borderRadius: '8px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    transition: 'all 0.2s ease',
  },
  formGroup: {
    marginBottom: '16px',
  },
  label: {
    display: 'block',
    fontSize: '13px',
    fontWeight: '500',
    color: 'var(--text-secondary)',
    marginBottom: '6px',
  },
  input: {
    width: '100%',
    padding: '12px 14px',
    background: 'var(--bg-tertiary)',
    border: '1px solid var(--border-color)',
    borderRadius: '10px',
    color: 'var(--text-primary)',
    fontSize: '14px',
    outline: 'none',
    transition: 'all 0.2s ease',
  },
  textarea: {
    width: '100%',
    padding: '12px 14px',
    background: 'var(--bg-tertiary)',
    border: '1px solid var(--border-color)',
    borderRadius: '10px',
    color: 'var(--text-primary)',
    fontSize: '14px',
    outline: 'none',
    minHeight: '100px',
    resize: 'vertical',
    fontFamily: 'inherit',
    transition: 'all 0.2s ease',
  },
  modalActions: {
    display: 'flex',
    justifyContent: 'flex-end',
    gap: '12px',
    marginTop: '24px',
  },
  cancelButton: {
    padding: '10px 20px',
    background: 'transparent',
    border: '1px solid var(--border-color)',
    borderRadius: '10px',
    color: 'var(--text-secondary)',
    fontSize: '14px',
    fontWeight: '500',
    cursor: 'pointer',
    transition: 'all 0.2s ease',
  },
  submitButton: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    padding: '10px 20px',
    background: 'linear-gradient(135deg, #6366f1 0%, #7c3aed 100%)',
    border: 'none',
    borderRadius: '10px',
    color: 'white',
    fontSize: '14px',
    fontWeight: '500',
    cursor: 'pointer',
    transition: 'all 0.2s ease',
  },
}

const agentIcons = {
  weather: { icon: Cloud, bg: 'linear-gradient(135deg, #3b82f6 0%, #06b6d4 100%)' },
  calculator: { icon: Calculator, bg: 'linear-gradient(135deg, #8b5cf6 0%, #6366f1 100%)' },
  reminder: { icon: Bell, bg: 'linear-gradient(135deg, #f59e0b 0%, #ef4444 100%)' },
  search: { icon: Search, bg: 'linear-gradient(135deg, #10b981 0%, #059669 100%)' },
  file: { icon: FileText, bg: 'linear-gradient(135deg, #ec4899 0%, #f43f5e 100%)' },
}

function AgentCard({ agent, onDelete, onTest }) {
  const iconConfig = agentIcons[agent.id] || { icon: Bot, bg: 'linear-gradient(135deg, #6366f1 0%, #7c3aed 100%)' }
  const Icon = iconConfig.icon
  const isBuiltin = agent.type === 'builtin'

  return (
    <div
      style={styles.card}
      onMouseEnter={(e) => {
        e.currentTarget.style.borderColor = 'var(--border-active)'
        e.currentTarget.style.transform = 'translateY(-2px)'
        e.currentTarget.style.boxShadow = '0 8px 24px rgba(0, 0, 0, 0.3)'
      }}
      onMouseLeave={(e) => {
        e.currentTarget.style.borderColor = 'var(--border-color)'
        e.currentTarget.style.transform = 'translateY(0)'
        e.currentTarget.style.boxShadow = 'none'
      }}
    >
      <div style={styles.cardHeader}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{ ...styles.cardIcon, background: iconConfig.bg, boxShadow: '0 4px 12px rgba(0,0,0,0.2)' }}>
            <Icon size={22} color="white" />
          </div>
          <div>
            <h3 style={styles.cardTitle}>{agent.name}</h3>
            <span style={{ ...styles.badge, ...(isBuiltin ? styles.badgeBuiltin : styles.badgeCustom) }}>
              {isBuiltin ? 'Built-in' : 'Custom'}
            </span>
          </div>
        </div>
      </div>

      <p style={styles.cardDescription}>{agent.description}</p>

      <div style={styles.cardActions}>
        <button
          onClick={() => onTest(agent)}
          style={{ ...styles.actionButton, ...styles.testButton }}
          onMouseEnter={(e) => e.currentTarget.style.background = 'rgba(99, 102, 241, 0.25)'}
          onMouseLeave={(e) => e.currentTarget.style.background = 'rgba(99, 102, 241, 0.15)'}
        >
          <Play size={14} />
          Test
        </button>
        {!isBuiltin && (
          <button
            onClick={() => onDelete(agent.id)}
            style={{ ...styles.actionButton, ...styles.deleteButton }}
            onMouseEnter={(e) => e.currentTarget.style.background = 'rgba(239, 68, 68, 0.25)'}
            onMouseLeave={(e) => e.currentTarget.style.background = 'rgba(239, 68, 68, 0.15)'}
          >
            <Trash2 size={14} />
            Delete
          </button>
        )}
      </div>
    </div>
  )
}

function CreateAgentModal({ isOpen, onClose, onSubmit, isLoading }) {
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    prompt_template: '',
  })

  if (!isOpen) return null

  const handleSubmit = (e) => {
    e.preventDefault()
    onSubmit(formData)
  }

  return (
    <div style={styles.modalOverlay} onClick={onClose}>
      <div style={styles.modal} onClick={(e) => e.stopPropagation()}>
        <div style={styles.modalHeader}>
          <h3 style={styles.modalTitle}>
            <Sparkles size={20} color="#6366f1" />
            Create Custom Agent
          </h3>
          <button style={styles.closeButton} onClick={onClose}>
            <X size={20} />
          </button>
        </div>

        <form onSubmit={handleSubmit}>
          <div style={styles.formGroup}>
            <label style={styles.label}>Name</label>
            <input
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              style={styles.input}
              placeholder="my_custom_agent"
              required
            />
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>Description</label>
            <input
              type="text"
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              style={styles.input}
              placeholder="What does this agent do?"
              required
            />
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>Prompt Template</label>
            <textarea
              value={formData.prompt_template}
              onChange={(e) => setFormData({ ...formData, prompt_template: e.target.value })}
              style={styles.textarea}
              placeholder="Use {variable} for input placeholders..."
              required
            />
          </div>

          <div style={styles.modalActions}>
            <button type="button" onClick={onClose} style={styles.cancelButton}>
              Cancel
            </button>
            <button type="submit" disabled={isLoading} style={styles.submitButton}>
              {isLoading && <Loader2 size={16} style={{ animation: 'spin 1s linear infinite' }} />}
              Create Agent
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

function AgentsPage() {
  const [isModalOpen, setIsModalOpen] = useState(false)
  const queryClient = useQueryClient()

  const { data: agents = [], isLoading } = useQuery({
    queryKey: ['agents'],
    queryFn: agentsApi.list,
  })

  const createMutation = useMutation({
    mutationFn: agentsApi.create,
    onSuccess: () => {
      queryClient.invalidateQueries(['agents'])
      setIsModalOpen(false)
    },
  })

  const deleteMutation = useMutation({
    mutationFn: agentsApi.delete,
    onSuccess: () => {
      queryClient.invalidateQueries(['agents'])
    },
  })

  const handleTest = async (agent) => {
    const input = prompt(`Enter test input for ${agent.name} (JSON):`, '{}')
    if (input) {
      try {
        const inputData = JSON.parse(input)
        const result = await agentsApi.test(agent.id, inputData)
        alert(`Result: ${JSON.stringify(result, null, 2)}`)
      } catch (e) {
        alert(`Error: ${e.message}`)
      }
    }
  }

  return (
    <div style={styles.container}>
      {/* Header */}
      <header style={styles.header}>
        <div>
          <h2 style={styles.headerTitle}>
            <Wrench size={22} color="#6366f1" />
            Agents
          </h2>
          <p style={styles.headerSubtitle}>
            Manage built-in and custom agents
          </p>
        </div>
        <button
          onClick={() => setIsModalOpen(true)}
          style={styles.createButton}
          onMouseEnter={(e) => e.currentTarget.style.transform = 'translateY(-2px)'}
          onMouseLeave={(e) => e.currentTarget.style.transform = 'translateY(0)'}
        >
          <Plus size={18} />
          Create Agent
        </button>
      </header>

      {/* Content */}
      <div style={styles.content}>
        {isLoading ? (
          <div style={styles.loader}>
            <div className="loader" />
          </div>
        ) : (
          <div style={styles.grid}>
            {agents.map((agent) => (
              <AgentCard
                key={agent.id}
                agent={agent}
                onDelete={(id) => {
                  if (confirm('Delete this agent?')) {
                    deleteMutation.mutate(id)
                  }
                }}
                onTest={handleTest}
              />
            ))}
          </div>
        )}
      </div>

      <CreateAgentModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        onSubmit={(data) => createMutation.mutate(data)}
        isLoading={createMutation.isPending}
      />
    </div>
  )
}

export default AgentsPage
