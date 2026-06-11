import { useState, useEffect } from 'react'
import { Play, Plus, ArrowRight, Calendar } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import api from '../services/api'
import Button from '../components/Button'
import Card from '../components/Card'
import Badge from '../components/Badge'
import FormInput from '../components/FormInput'
import Spinner from '../components/Spinner'
import Alert from '../components/Alert'

export default function Dashboard() {
  const navigate = useNavigate()
  const [projects, setProjects] = useState([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(false)
  const [formData, setFormData] = useState({
    client_name: '',
    project_name: '',
    raw_transcript: ''
  })

  useEffect(() => {
    fetchProjects()
  }, [])

  const fetchProjects = async () => {
    try {
      setLoading(true)
      const response = await api.get('/projects')
      setProjects(response.data.projects || [])
    } catch (error) {
      console.error('Error fetching projects:', error)
      setError('Failed to load projects. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleCreateProject = async (e) => {
    e.preventDefault()
    try {
      setSubmitting(true)
      setError(null)
      const response = await api.post('/projects', formData)
      setSuccess(true)
      setFormData({ client_name: '', project_name: '', raw_transcript: '' })
      setShowForm(false)
      setTimeout(() => setSuccess(false), 3000)
      fetchProjects()
    } catch (error) {
      console.error('Error creating project:', error)
      setError(error.response?.data?.detail || 'Failed to create project. Please try again.')
    } finally {
      setSubmitting(false)
    }
  }

  const handleExecuteProject = (projectId) => {
    navigate(`/projects/${projectId}`)
  }

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    })
  }

  const getStatusConfig = (status) => {
    const statusMap = {
      created: { badge: 'secondary', label: 'Created', icon: '○' },
      complete: { badge: 'success', label: 'Complete', icon: '✓' },
      discovery_complete: { badge: 'info', label: 'Discovery Done', icon: '◐' },
      requirements_complete: { badge: 'info', label: 'Requirements Done', icon: '◐' },
    }
    return statusMap[status] || statusMap.created
  }

  return (
    <main className="container-custom py-8 md:py-12 space-y-8">
      {/* Header Section */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-6 animate-fade-in-up">
        <div>
          <h1 className="section-title">Projects Dashboard</h1>
          <p className="text-gray-400">
            Create and manage FDE Copilot analysis projects. {projects.length} project{projects.length !== 1 ? 's' : ''} in total.
          </p>
        </div>
        <Button
          variant="primary"
          size="lg"
          onClick={() => setShowForm(!showForm)}
          className="flex items-center gap-2 w-full md:w-auto justify-center"
        >
          <Plus size={20} /> New Project
        </Button>
      </div>

      {/* Alerts */}
      {error && (
        <Alert variant="error" title="Error" onClose={() => setError(null)}>
          {error}
        </Alert>
      )}
      {success && (
        <Alert variant="success" title="Success" onClose={() => setSuccess(false)}>
          Project created successfully!
        </Alert>
      )}

      {/* Create Project Form */}
      {showForm && (
        <Card accent className="space-y-6 animate-bounce-in">
          <div>
            <h3 className="text-xl font-bold text-gray-100 mb-2">Create New Project</h3>
            <p className="text-sm text-gray-400">Enter your transcript or description for FDE Copilot analysis</p>
          </div>

          <form onSubmit={handleCreateProject} className="space-y-5">
            <FormInput
              label="Client Name"
              placeholder="e.g., Acme Corporation"
              value={formData.client_name}
              onChange={(e) => setFormData({ ...formData, client_name: e.target.value })}
              required
            />

            <FormInput
              label="Project Name"
              placeholder="e.g., Invoice Automation System"
              value={formData.project_name}
              onChange={(e) => setFormData({ ...formData, project_name: e.target.value })}
              required
            />

            <div className="flex flex-col gap-2">
              <label className="text-sm font-semibold text-gray-200">
                Transcript or Description <span className="text-error-500">*</span>
              </label>
              <textarea
                placeholder="Describe your requirements, business needs, or paste a transcript here..."
                value={formData.raw_transcript}
                onChange={(e) => setFormData({ ...formData, raw_transcript: e.target.value })}
                className="input-field min-h-40 font-mono text-sm resize-none"
                required
              />
            </div>

            <div className="flex gap-3 pt-4">
              <Button
                variant="primary"
                type="submit"
                disabled={submitting}
                className="flex-1 flex items-center justify-center gap-2"
              >
                {submitting ? (
                  <>
                    <Spinner size="sm" /> Creating...
                  </>
                ) : (
                  'Create Project'
                )}
              </Button>
              <Button
                variant="outline"
                type="button"
                onClick={() => setShowForm(false)}
                className="flex-1"
              >
                Cancel
              </Button>
            </div>
          </form>
        </Card>
      )}

      {/* Projects Grid */}
      {loading ? (
        <div className="flex flex-col items-center justify-center h-64 gap-4">
          <Spinner size="lg" />
          <p className="text-gray-400">Loading projects...</p>
        </div>
      ) : projects.length === 0 ? (
        <Card className="text-center py-12">
          <div className="space-y-4">
            <p className="text-gray-400 text-lg">No projects yet</p>
            <p className="text-gray-500 text-sm">Create your first project to get started with FDE Copilot analysis</p>
            <Button
              variant="primary"
              onClick={() => setShowForm(true)}
              className="inline-flex items-center gap-2"
            >
              <Plus size={18} /> Create First Project
            </Button>
          </div>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {projects.map((project, index) => {
            const statusConfig = getStatusConfig(project.status)
            return (
              <Card
                key={project.id}
                interactive
                className="flex flex-col justify-between"
              >
                <div className="space-y-3 flex-1">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex-1 min-w-0">
                      <h3 className="text-lg font-bold text-gray-100 truncate hover:text-cyan-400 transition-colors">
                        {project.project_name}
                      </h3>
                      <p className="text-sm text-gray-400 truncate">{project.client_name}</p>
                    </div>
                  </div>

                  <Badge variant={statusConfig.badge} className="w-fit">
                    {statusConfig.icon} {statusConfig.label}
                  </Badge>

                  {project.created_at && (
                    <div className="flex items-center gap-2 text-xs text-gray-500">
                      <Calendar size={14} />
                      {formatDate(project.created_at)}
                    </div>
                  )}
                </div>

                <button
                  onClick={() => handleExecuteProject(project.id)}
                  className="mt-4 w-full flex items-center justify-center gap-2 px-4 py-3 bg-gradient-to-r from-cyan-400 to-cyan-500 text-dark-900 font-semibold rounded-lg hover:shadow-glow-cyan transition-all duration-300 hover:-translate-y-0.5 active:scale-95"
                >
                  <Play size={18} />
                  View & Execute
                  <ArrowRight size={16} />
                </button>
              </Card>
            )
          })}
        </div>
      )}
    </main>
  )
}
