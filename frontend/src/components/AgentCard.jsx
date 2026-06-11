import React from 'react'
import { CheckCircle, Clock, AlertCircle, Zap } from 'lucide-react'
import Badge from './Badge'

const AgentCard = ({
  agentNumber,
  agentName,
  status = 'pending',
  executionTime,
  output,
  className = '',
}) => {
  const statusConfig = {
    pending: { color: 'secondary', icon: Clock, label: 'Pending' },
    running: { color: 'warning', icon: Zap, label: 'Running', animated: true },
    completed: { color: 'success', icon: CheckCircle, label: 'Completed' },
    failed: { color: 'error', icon: AlertCircle, label: 'Failed' },
  }

  const config = statusConfig[status] || statusConfig.pending
  const StatusIcon = config.icon

  return (
    <div
      className={`list-item bg-dark-800 border border-dark-700 rounded-lg p-4 hover:border-cyan-400 hover:shadow-card-hover transition-all duration-300 ${className}`}
    >
      <div className="flex items-start justify-between gap-3 mb-3">
        <div className="flex items-center gap-3 flex-1">
          <div className="flex-shrink-0 w-10 h-10 bg-dark-700 rounded-lg flex items-center justify-center font-bold text-cyan-400">
            {agentNumber}
          </div>
          <div className="flex-1 min-w-0">
            <h3 className="font-semibold text-gray-100 truncate">{agentName}</h3>
            <p className="text-xs text-gray-500">Agent #{agentNumber}</p>
          </div>
        </div>
        <Badge variant={config.color} className={config.animated ? 'animate-pulse-fast' : ''}>
          <div className="flex items-center gap-1">
            <StatusIcon size={14} />
            {config.label}
          </div>
        </Badge>
      </div>

      {executionTime && (
        <div className="text-xs text-gray-400 mb-2">
          Execution time: <span className="text-cyan-400 font-semibold">{executionTime}ms</span>
        </div>
      )}

      {output && (
        <div className="mt-3 p-3 bg-dark-700 bg-opacity-50 rounded border border-dark-600 text-xs">
          <p className="text-gray-400 line-clamp-3">{JSON.stringify(output).substring(0, 150)}...</p>
        </div>
      )}
    </div>
  )
}

export default AgentCard
