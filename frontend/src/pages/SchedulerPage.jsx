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
} from 'lucide-react'
import { schedulerApi, agentsApi } from '../services/api'
import { format } from 'date-fns'
import clsx from 'clsx'

function ScheduleCard({ schedule, onToggle, onDelete, onRunNow }) {
  return (
    <div className="bg-white rounded-xl border border-gray-200 p-5">
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-3">
          <div
            className={clsx(
              'w-10 h-10 rounded-lg flex items-center justify-center',
              schedule.enabled ? 'bg-green-100' : 'bg-gray-100'
            )}
          >
            <Clock
              className={clsx(
                'w-5 h-5',
                schedule.enabled ? 'text-green-600' : 'text-gray-400'
              )}
            />
          </div>
          <div>
            <h3 className="font-semibold text-gray-800">{schedule.name}</h3>
            <span className="text-xs text-gray-500">
              Agent: {schedule.agent_id}
            </span>
          </div>
        </div>
        <span
          className={clsx(
            'text-xs px-2 py-1 rounded-full',
            schedule.enabled
              ? 'bg-green-100 text-green-700'
              : 'bg-gray-100 text-gray-600'
          )}
        >
          {schedule.enabled ? 'Active' : 'Paused'}
        </span>
      </div>

      <div className="text-sm text-gray-600 space-y-1 mb-4">
        <p>
          <span className="font-medium">Type:</span> {schedule.schedule_type}
        </p>
        <p>
          <span className="font-medium">Config:</span>{' '}
          {JSON.stringify(schedule.schedule_config)}
        </p>
        {schedule.next_run && (
          <p>
            <span className="font-medium">Next run:</span>{' '}
            {format(new Date(schedule.next_run), 'PPpp')}
          </p>
        )}
        {schedule.last_run && (
          <p>
            <span className="font-medium">Last run:</span>{' '}
            {format(new Date(schedule.last_run), 'PPpp')}
          </p>
        )}
      </div>

      <div className="flex gap-2">
        <button
          onClick={() => onToggle(schedule.id)}
          className={clsx(
            'flex items-center gap-1 px-3 py-1.5 text-sm rounded-lg transition-colors',
            schedule.enabled
              ? 'text-orange-600 hover:bg-orange-50'
              : 'text-green-600 hover:bg-green-50'
          )}
        >
          {schedule.enabled ? (
            <>
              <Pause className="w-4 h-4" />
              Pause
            </>
          ) : (
            <>
              <Play className="w-4 h-4" />
              Resume
            </>
          )}
        </button>
        <button
          onClick={() => onRunNow(schedule.id)}
          className="flex items-center gap-1 px-3 py-1.5 text-sm text-primary-600 hover:bg-primary-50 rounded-lg transition-colors"
        >
          <RotateCw className="w-4 h-4" />
          Run Now
        </button>
        <button
          onClick={() => onDelete(schedule.id)}
          className="flex items-center gap-1 px-3 py-1.5 text-sm text-red-600 hover:bg-red-50 rounded-lg transition-colors"
        >
          <Trash2 className="w-4 h-4" />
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
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div className="bg-white rounded-xl w-full max-w-lg mx-4 p-6 max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold">Create Schedule</h3>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600">
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Name
            </label>
            <input
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
              placeholder="My scheduled task"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Agent
            </label>
            <select
              value={formData.agent_id}
              onChange={(e) =>
                setFormData({ ...formData, agent_id: e.target.value })
              }
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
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

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Schedule Type
            </label>
            <select
              value={formData.schedule_type}
              onChange={(e) =>
                setFormData({ ...formData, schedule_type: e.target.value })
              }
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            >
              <option value="interval">Interval</option>
              <option value="cron">Cron</option>
              <option value="date">One-time</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Schedule Config (JSON)
            </label>
            <textarea
              value={configInput}
              onChange={(e) => setConfigInput(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 font-mono text-sm h-20"
              placeholder='{"hours": 1}'
            />
            <p className="text-xs text-gray-500 mt-1">
              Interval: {"{"}"hours": 1{"}"} | Cron: {"{"}"hour": 9, "minute": 0{"}"} | Date:{' '}
              {"{"}"run_date": "2024-12-31T09:00:00"{"}"}
            </p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Input Data (JSON)
            </label>
            <textarea
              value={inputDataStr}
              onChange={(e) => setInputDataStr(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 font-mono text-sm h-20"
              placeholder='{"location": "Taipei"}'
            />
          </div>

          <div className="flex justify-end gap-3 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isLoading}
              className="px-4 py-2 bg-primary-500 text-white rounded-lg hover:bg-primary-600 disabled:opacity-50 transition-colors flex items-center gap-2"
            >
              {isLoading && <Loader2 className="w-4 h-4 animate-spin" />}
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
    <div className="h-full overflow-y-auto">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold text-gray-800">Scheduler</h2>
            <p className="text-sm text-gray-500">
              Schedule agents to run automatically
            </p>
          </div>
          <button
            onClick={() => setIsModalOpen(true)}
            className="flex items-center gap-2 px-4 py-2 bg-primary-500 text-white rounded-lg hover:bg-primary-600 transition-colors"
          >
            <Plus className="w-4 h-4" />
            Create Schedule
          </button>
        </div>
      </header>

      {/* Content */}
      <div className="p-6">
        {isLoading ? (
          <div className="flex justify-center py-12">
            <Loader2 className="w-8 h-8 animate-spin text-primary-500" />
          </div>
        ) : schedules.length === 0 ? (
          <div className="text-center py-12 text-gray-500">
            <Calendar className="w-16 h-16 mx-auto mb-4 text-gray-300" />
            <p className="text-lg">No scheduled tasks</p>
            <p className="text-sm">Create a schedule to automate agent execution</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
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
