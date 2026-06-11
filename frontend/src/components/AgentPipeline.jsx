import React from 'react'
import { CheckCircle, Clock, AlertCircle, Zap } from 'lucide-react'
import AgentCard from './AgentCard'

const AgentPipeline = ({ agents = [], currentAgent = null, className = '' }) => {
  const agentNames = [
    'Discovery Agent',
    'Requirements Agent',
    'Requirements Reviewer',
    'Solution Architect',
    'Risk Manager',
    'Roadmap Engineer',
    'Feasibility Analyzer',
    'Cost Optimizer',
    'Security Auditor',
  ]

  const getAgentStatus = (index) => {
    const agentData = agents.find((a) => a.agent_number === index + 1)
    if (!agentData) {
      return 'pending'
    }
    if (agentData.status === 'running') return 'running'
    if (agentData.status === 'completed') return 'completed'
    if (agentData.status === 'failed') return 'failed'
    return 'pending'
  }

  const overallProgress = (agents.filter((a) => a.status === 'completed').length / agents.length) * 100

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Progress Bar */}
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-100">Pipeline Progress</h3>
          <span className="text-sm text-cyan-400 font-semibold">{Math.round(overallProgress)}%</span>
        </div>
        <div className="w-full bg-dark-700 rounded-full h-2 overflow-hidden">
          <div
            className="bg-gradient-to-r from-cyan-400 to-cyan-500 h-full transition-all duration-500 ease-out"
            style={{ width: `${overallProgress}%` }}
          ></div>
        </div>
      </div>

      {/* Agent Timeline */}
      <div className="space-y-3">
        <h4 className="text-sm font-semibold text-gray-400 uppercase tracking-wider">Agent Execution</h4>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {agentNames.map((name, index) => (
            <AgentCard
              key={index}
              agentNumber={index + 1}
              agentName={name}
              status={getAgentStatus(index)}
              executionTime={agents.find((a) => a.agent_number === index + 1)?.execution_time_ms}
              output={agents.find((a) => a.agent_number === index + 1)?.output}
            />
          ))}
        </div>
      </div>

      {/* Status Summary */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 pt-4 border-t border-dark-700">
        <div className="text-center">
          <div className="text-2xl font-bold text-success-500">
            {agents.filter((a) => a.status === 'completed').length}
          </div>
          <p className="text-xs text-gray-400">Completed</p>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-warning-500">
            {agents.filter((a) => a.status === 'running').length}
          </div>
          <p className="text-xs text-gray-400">Running</p>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-gray-400">
            {agents.filter((a) => a.status === 'pending').length}
          </div>
          <p className="text-xs text-gray-400">Pending</p>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-error-500">
            {agents.filter((a) => a.status === 'failed').length}
          </div>
          <p className="text-xs text-gray-400">Failed</p>
        </div>
      </div>
    </div>
  )
}

export default AgentPipeline
