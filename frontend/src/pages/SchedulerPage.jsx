import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import {
  Plus,
  Calendar,
  Trash2,
  Play,
  Pause,
  X,
  Loader2,
  Clock,
  RotateCw,
  Timer,
  Sparkles,
} from 'lucide-react'
import { schedulerApi, agentsApi } from '../services/api'
import { format } from 'date-fns'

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
    gridTemplateColumns: 'repeat(auto-fill, minmax(380px, 1fr))',
    gap: '20px',
  },
  emptyState: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    padding: '80px 24px',
    color: 'var(--text-muted)',
    textAlign: 'center',
  },
  emptyIcon: {
    width: '80px',
    height: '80px',
    background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.2) 0%, rgba(124, 58, 237, 0.2) 100%)',
    borderRadius: '24px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: '16px',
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
    marginBottom: '16px',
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
  statusBadge: {
    fontSize: '11px',
    padding: '4px 10px',
    borderRadius: '20px',
    fontWeight: '500',
    display: 'flex',
    alignItems: 'center',
    gap: '4px',
  },
  statusActive: {
    background: 'rgba(34, 197, 94, 0.15)',
    color: '#4ade80',
    border: '1px solid rgba(34, 197, 94, 0.3)',
  },
  statusPaused: {
    background: 'rgba(234, 179, 8, 0.15)',
    color: '#facc15',
    border: '1px solid rgba(234, 179, 8, 0.3)',
  },
  infoGrid: {
    display: 'grid',
    gridTemplateColumns: '1fr 1fr',
    gap: '12px',
    marginBottom: '16px',
  },
  infoItem: {
    background: 'var(--bg-tertiary)',
    padding: '12px',
    borderRadius: '10px',
  },
  infoLabel: {
    fontSize: '11px',
    color: 'var(--text-muted)',
    marginBottom: '4px',
    textTransform: 'uppercase',
    letterSpacing: '0.5px',
  },
  infoValue: {
    fontSize: '13px',
    color: 'var(--text-primary)',
    fontWeight: '500',
  },
  cardActions: {
    display: 'flex',
    gap: '8px',
    flexWrap: 'wrap',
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
  pauseButton: {
    background: 'rgba(234, 179, 8, 0.15)',
    color: '#facc15',
  },
  resumeButton: {
    background: 'rgba(34, 197, 94, 0.15)',
    color: '#4ade80',
  },
  runButton: {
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
    maxWidth: '520px',
    margin: '16px',
    padding: '24px',
    maxHeight: '90vh',
    overflowY: 'auto',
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
  hint: {
    fontSize: '11px',
    color: 'var(--text-muted)',
    marginTop: '4px',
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
  select: {
    width: '100%',
    padding: '12px 14px',
    background: 'var(--bg-tertiary)',
    border: '1px solid var(--border-color)',
    borderRadius: '10px',
    color: 'var(--text-primary)',
    fontSize: '14px',
    outline: 'none',
    cursor: 'pointer',
  },
  textarea: {
    width: '100%',
    padding: '12px 14px',
    background: 'var(--bg-tertiary)',
    border: '1px solid var(--border-color)',
    borderRadius: '10px',
    color: 'var(--text-primary)',
    fontSize: '13px',
    fontFamily: 'monospace',
    outline: 'none',
    minHeight: '80px',
    resize: 'vertical',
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
  },
}

function ScheduleCard({ schedule, onToggle, onDelete, onRunNow }) {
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
          <div
            style={{
              ...styles.cardIcon,
              background: schedule.enabled
                ? 'linear-gradient(135deg, #22c55e 0%, #10b981 100%)'
                : 'linear-gradient(135deg, #6b7280 0%, #4b5563 100%)',
              boxShadow: schedule.enabled ? '0 4px 12px rgba(34, 197, 94, 0.3)' : 'none',
            }}
          >
            <Timer size={22} color="white" />
          </div>
          <div>
            <h3 style={styles.cardTitle}>{schedule.name}</h3>
            <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
              Agent: {schedule.agent_id}
            </span>
          </div>
        </div>
        <span style={{ ...styles.statusBadge, ...(schedule.enabled ? styles.statusActive : styles.statusPaused) }}>
          <span style={{ width: 6, height: 6, borderRadius: '50%', background: 'currentColor' }} />
          {schedule.enabled ? 'Active' : 'Paused'}
        </span>
      </div>

      <div style={styles.infoGrid}>
        <div style={styles.infoItem}>
          <div style={styles.infoLabel}>Type</div>
          <div style={styles.infoValue}>{schedule.schedule_type}</div>
        </div>
        <div style={styles.infoItem}>
          <div style={styles.infoLabel}>Config</div>
          <div style={{ ...styles.infoValue, fontSize: '11px', fontFamily: 'monospace' }}>
            {JSON.stringify(schedule.schedule_config)}
          </div>
        </div>
        {schedule.next_run && (
          <div style={styles.infoItem}>
            <div style={styles.infoLabel}>Next Run</div>
            <div style={styles.infoValue}>
              {format(new Date(schedule.next_run), 'MMM d, HH:mm')}
            </div>
          </div>
        )}
        {schedule.last_run && (
          <div style={styles.infoItem}>
            <div style={styles.infoLabel}>Last Run</div>
            <div style={styles.infoValue}>
              {format(new Date(schedule.last_run), 'MMM d, HH:mm')}
            </div>
          </div>
        )}
      </div>

      <div style={styles.cardActions}>
        <button
          onClick={() => onToggle(schedule.id)}
          style={{
            ...styles.actionButton,
            ...(schedule.enabled ? styles.pauseButton : styles.resumeButton),
          }}
        >
          {schedule.enabled ? <Pause size={14} /> : <Play size={14} />}
          {schedule.enabled ? 'Pause' : 'Resume'}
        </button>
        <button
          onClick={() => onRunNow(schedule.id)}
          style={{ ...styles.actionButton, ...styles.runButton }}
        >
          <RotateCw size={14} />
          Run Now
        </button>
        <button
          onClick={() => onDelete(schedule.id)}
          style={{ ...styles.actionButton, ...styles.deleteButton }}
        >
          <Trash2 size={14} />
          Delete
        </button>
      </div>
    </div>
  )
}

function CreateScheduleModal({ isOpen, onClose, onSubmit, isLoading, agents }) {
  const [formData, setFormData] = useState({
    name: '',
    agent_id: '',
    schedule_type: 'interval',
    schedule_config: {},
    input_data: {},
  })

  const [configInput, setConfigInput] = useState('{"hours": 1}')
  const [inputDataStr, setInputDataStr] = useState('{}')

  if (!isOpen) return null

  const handleSubmit = (e) => {
    e.preventDefault()
    try {
      const data = {
        ...formData,
        schedule_config: JSON.parse(configInput),
        input_data: JSON.parse(inputDataStr),
      }
      onSubmit(data)
    } catch (err) {
      alert('Invalid JSON in config or input data')
    }
  }

  return (
    <div style={styles.modalOverlay} onClick={onClose}>
      <div style={styles.modal} onClick={(e) => e.stopPropagation()}>
        <div style={styles.modalHeader}>
          <h3 style={styles.modalTitle}>
            <Sparkles size={20} color="#6366f1" />
            Create Schedule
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
              placeholder="My scheduled task"
              required
            />
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>Agent</label>
            <select
              value={formData.agent_id}
              onChange={(e) => setFormData({ ...formData, agent_id: e.target.value })}
              style={styles.select}
              required
            >
              <option value="">Select an agent</option>
              {agents.map((agent) => (
                <option key={agent.id} value={agent.id}>
                  {agent.name}
                </option>
              ))}
            </select>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>Schedule Type</label>
            <select
              value={formData.schedule_type}
              onChange={(e) => setFormData({ ...formData, schedule_type: e.target.value })}
              style={styles.select}
            >
              <option value="interval">Interval</option>
              <option value="cron">Cron</option>
              <option value="date">One-time</option>
            </select>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>Schedule Config (JSON)</label>
            <textarea
              value={configInput}
              onChange={(e) => setConfigInput(e.target.value)}
              style={styles.textarea}
              placeholder='{"hours": 1}'
            />
            <p style={styles.hint}>
              Interval: {`{"hours": 1}`} | Cron: {`{"hour": 9, "minute": 0}`} | Date: {`{"run_date": "2024-12-31"}`}
            </p>
          </div>

          <div style={styles.formGroup}>
            <label style={styles.label}>Input Data (JSON)</label>
            <textarea
              value={inputDataStr}
              onChange={(e) => setInputDataStr(e.target.value)}
              style={styles.textarea}
              placeholder='{"location": "Taipei"}'
            />
          </div>

          <div style={styles.modalActions}>
            <button type="button" onClick={onClose} style={styles.cancelButton}>
              Cancel
            </button>
            <button type="submit" disabled={isLoading} style={styles.submitButton}>
              {isLoading && <Loader2 size={16} style={{ animation: 'spin 1s linear infinite' }} />}
              Create Schedule
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

function SchedulerPage() {
  const [isModalOpen, setIsModalOpen] = useState(false)
  const queryClient = useQueryClient()

  const { data: schedules = [], isLoading } = useQuery({
    queryKey: ['schedules'],
    queryFn: schedulerApi.list,
  })

  const { data: agents = [] } = useQuery({
    queryKey: ['agents'],
    queryFn: agentsApi.list,
  })

  const createMutation = useMutation({
    mutationFn: schedulerApi.create,
    onSuccess: () => {
      queryClient.invalidateQueries(['schedules'])
      setIsModalOpen(false)
    },
  })

  const deleteMutation = useMutation({
    mutationFn: schedulerApi.delete,
    onSuccess: () => {
      queryClient.invalidateQueries(['schedules'])
    },
  })

  const toggleMutation = useMutation({
    mutationFn: schedulerApi.toggle,
    onSuccess: () => {
      queryClient.invalidateQueries(['schedules'])
    },
  })

  const runNowMutation = useMutation({
    mutationFn: schedulerApi.runNow,
    onSuccess: (data) => {
      alert(`Schedule executed at ${data.last_run}`)
      queryClient.invalidateQueries(['schedules'])
    },
  })

  return (
    <div style={styles.container}>
      {/* Header */}
      <header style={styles.header}>
        <div>
          <h2 style={styles.headerTitle}>
            <Clock size={22} color="#6366f1" />
            Scheduler
          </h2>
          <p style={styles.headerSubtitle}>
            Schedule agents to run automatically
          </p>
        </div>
        <button
          onClick={() => setIsModalOpen(true)}
          style={styles.createButton}
          onMouseEnter={(e) => e.currentTarget.style.transform = 'translateY(-2px)'}
          onMouseLeave={(e) => e.currentTarget.style.transform = 'translateY(0)'}
        >
          <Plus size={18} />
          Create Schedule
        </button>
      </header>

      {/* Content */}
      <div style={styles.content}>
        {isLoading ? (
          <div style={styles.loader}>
            <div className="loader" />
          </div>
        ) : schedules.length === 0 ? (
          <div style={styles.emptyState}>
            <div style={styles.emptyIcon}>
              <Calendar size={36} color="#6366f1" />
            </div>
            <div>
              <p style={{ fontSize: '18px', color: 'var(--text-primary)', marginBottom: '8px' }}>
                No scheduled tasks
              </p>
              <p style={{ fontSize: '14px' }}>
                Create a schedule to automate agent execution
              </p>
            </div>
          </div>
        ) : (
          <div style={styles.grid}>
            {schedules.map((schedule) => (
              <ScheduleCard
                key={schedule.id}
                schedule={schedule}
                onToggle={(id) => toggleMutation.mutate(id)}
                onDelete={(id) => {
                  if (confirm('Delete this schedule?')) {
                    deleteMutation.mutate(id)
                  }
                }}
                onRunNow={(id) => runNowMutation.mutate(id)}
              />
            ))}
          </div>
        )}
      </div>

      <CreateScheduleModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        onSubmit={(data) => createMutation.mutate(data)}
        isLoading={createMutation.isPending}
        agents={agents}
      />
    </div>
  )
}

export default SchedulerPage
