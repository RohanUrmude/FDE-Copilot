import { useParams, useNavigate } from 'react-router-dom'
import { useState, useEffect } from 'react'
import { Rocket, Calendar, Copy, ChevronDown, ChevronUp, Home } from 'lucide-react'
import api from '../services/api'
import Button from '../components/Button'
import Card from '../components/Card'
import Badge from '../components/Badge'
import Spinner from '../components/Spinner'
import Alert from '../components/Alert'
import AgentPipeline from '../components/AgentPipeline'
import FormattedResults from '../components/FormattedResults'

export default function ProjectDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [project, setProject] = useState(null)
  const [jobData, setJobData] = useState(null)
  const [jobId, setJobId] = useState(null)
  const [loading, setLoading] = useState(true)
  const [executing, setExecuting] = useState(false)
  const [error, setError] = useState(null)
  const [expandedAgent, setExpandedAgent] = useState(null)

  useEffect(() => {
    fetchProject()
  }, [id])

  useEffect(() => {
    // Poll job progress every 2 seconds while executing
    if (!executing || !jobId) return

    const pollJob = async () => {
      try {
        const response = await api.get(`/jobs/${jobId}`)
        setJobData(response.data)

        // Stop polling when job is complete or failed
        if (response.data.status === 'completed' || response.data.status === 'failed') {
          setExecuting(false)
          await fetchProject()
        }
      } catch (error) {
        console.error('Error polling job:', error)
      }
    }

    const interval = setInterval(pollJob, 2000)
    pollJob() // Poll immediately
    return () => clearInterval(interval)
  }, [executing, jobId])

  const fetchProject = async () => {
    try {
      const response = await api.get(`/projects/${id}`)
      setProject(response.data)
      setError(null)
    } catch (error) {
      console.error('Error fetching project:', error)
      setError('Failed to load project. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const executeAgent = async () => {
    try {
      setExecuting(true)
      setError(null)
      const response = await api.post(`/projects/${id}/execute`, {})
      setJobId(response.data.job_id)
      setJobData(null)
    } catch (error) {
      console.error('Error executing agents:', error)
      setError(error.response?.data?.detail || 'Failed to execute pipeline. Please try again.')
      setExecuting(false)
    }
  }

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  const getStatusConfig = (status) => {
    const statusMap = {
      created: { badge: 'secondary', label: 'Created' },
      complete: { badge: 'success', label: 'Complete' },
      discovery_complete: { badge: 'info', label: 'Discovery Complete' },
      requirements_complete: { badge: 'info', label: 'Requirements Complete' },
    }
    return statusMap[status] || statusMap.created
  }

  if (loading) {
    return (
      <main className="container-custom py-12 flex flex-col items-center justify-center min-h-screen gap-4">
        <Spinner size="lg" />
        <p className="text-gray-400">Loading project...</p>
      </main>
    )
  }

  if (!project) {
    return (
      <main className="container-custom py-12">
        <Alert variant="error" title="Project Not Found">
          The project you're looking for doesn't exist or has been deleted.
        </Alert>
        <Button variant="outline" onClick={() => navigate('/dashboard')} className="mt-6">
          Back to Dashboard
        </Button>
      </main>
    )
  }

  const statusConfig = getStatusConfig(project.status)
  const pipeline = project.pipeline || []

  return (
    <main className="container-custom py-8 md:py-12 space-y-8">
      {/* Breadcrumb & Header */}
      <div className="flex items-center justify-between mb-8 animate-fade-in-up">
        <button
          onClick={() => navigate('/dashboard')}
          className="flex items-center gap-2 text-gray-400 hover:text-cyan-400 transition-colors"
        >
          <Home size={20} /> Dashboard
        </button>
      </div>

      {error && (
        <Alert variant="error" title="Error" onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      {/* Project Header */}
      <Card accent className="space-y-6 animate-fade-in-up">
        <div className="space-y-4">
          <div className="flex items-start justify-between gap-4">
            <div className="flex-1">
              <h1 className="text-4xl md:text-5xl font-bold text-gray-100 mb-2">{project.project_name}</h1>
              <p className="text-lg text-gray-400 mb-4">{project.client_name}</p>
            </div>
            <Badge variant={statusConfig.badge}>{statusConfig.label}</Badge>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 pt-4 border-t border-dark-700">
            <div>
              <p className="text-xs text-gray-500 uppercase tracking-wide mb-1">Status</p>
              <p className="font-semibold text-gray-100 capitalize">{project.status}</p>
            </div>
            <div>
              <p className="text-xs text-gray-500 uppercase tracking-wide mb-1">Created</p>
              <p className="font-semibold text-gray-100 flex items-center gap-2">
                <Calendar size={14} /> {formatDate(project.created_at)}
              </p>
            </div>
            {project.updated_at && (
              <div>
                <p className="text-xs text-gray-500 uppercase tracking-wide mb-1">Updated</p>
                <p className="font-semibold text-gray-100">{formatDate(project.updated_at)}</p>
              </div>
            )}
          </div>
        </div>

        {/* Transcript Preview */}
        <div className="space-y-2">
          <h3 className="text-sm font-semibold text-gray-400 uppercase tracking-wider">Transcript</h3>
          <div className="bg-dark-700 bg-opacity-50 rounded-lg p-4 border border-dark-600 max-h-40 overflow-y-auto">
            <p className="text-gray-300 text-sm font-mono">{project.raw_transcript || 'No transcript provided'}</p>
          </div>
        </div>

        {/* Execute Button */}
        <Button
          variant="primary"
          size="lg"
          onClick={executeAgent}
          disabled={executing}
          className="w-full flex items-center justify-center gap-2"
        >
          {executing ? (
            <>
              <Spinner size="sm" /> Executing 9-Agent Pipeline...
            </>
          ) : (
            <>
              <Rocket size={20} /> Execute 9-Agent Pipeline
            </>
          )}
        </Button>
      </Card>

      {/* Agent Pipeline Visualization */}
      <Card className="space-y-6">
        <h2 className="text-2xl font-bold text-gray-100">9-Agent Pipeline Execution</h2>
        {jobData ? (
          <>
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-semibold text-gray-100">Pipeline Progress</h3>
                <span className="text-sm text-cyan-400 font-semibold">{jobData.progress_percent}%</span>
              </div>
              <div className="w-full bg-dark-700 rounded-full h-3 overflow-hidden">
                <div
                  className="bg-gradient-to-r from-cyan-400 to-blue-500 h-full transition-all duration-500 ease-out"
                  style={{ width: `${jobData.progress_percent}%` }}
                ></div>
              </div>
              <p className="text-sm text-gray-400">{jobData.current_step}</p>
            </div>
            <AgentPipeline agents={jobData.agents_completed || []} />
          </>
        ) : (
          <AgentPipeline agents={pipeline} />
        )}
      </Card>

      {/* Formatted Results with Download Options */}
      {jobData?.agents_completed?.length > 0 && (
        <FormattedResults jobData={jobData} projectName={project.project_name} projectId={project.id} />
      )}
    </main>
  )
}
