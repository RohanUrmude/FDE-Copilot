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
    const agentNumber = index + 1
    const agentData = agents.find((a) => a.stage === agentNumber)

    // If agent exists in completed array, it's completed
    if (agentData) {
      return 'completed'
    }

    // If this is the next agent after completed ones, it's running
    if (agentNumber === agents.length + 1) {
      return 'running'
    }

    // All others are pending
    return 'pending'
  }

  const completedCount = agents.length
  const runningCount = completedCount < 9 ? 1 : 0
  const pendingCount = 9 - completedCount - runningCount
  const overallProgress = (completedCount / 9) * 100

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Progress Bar */}
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-100">Pipeline Progress</h3>
          <span className="text-sm text-cyan-400 font-semibold">{Math.round(overallProgress)}%</span>
        </div>
        <div className="w-full bg-dark-700 rounded-full h-3 overflow-hidden">
          <div
            className="bg-gradient-to-r from-cyan-400 to-blue-500 h-full transition-all duration-500 ease-out"
            style={{ width: `${overallProgress}%` }}
          ></div>
        </div>
      </div>

      {/* Agent Timeline */}
      <div className="space-y-3">
        <h4 className="text-sm font-semibold text-gray-400 uppercase tracking-wider">Agent Execution</h4>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {agentNames.map((name, index) => {
            const agentNumber = index + 1
            const agentData = agents.find((a) => a.stage === agentNumber)
            const status = getAgentStatus(index)

            return (
              <AgentCard
                key={index}
                agentNumber={agentNumber}
                agentName={name}
                status={status}
                executionTime={agentData?.execution_time_ms}
                output={agentData?.output}
              />
            )
          })}
        </div>
      </div>

      {/* Status Summary */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 pt-4 border-t border-dark-700">
        <div className="text-center">
          <div className="text-2xl font-bold text-green-500">
            {completedCount}
          </div>
          <p className="text-xs text-gray-400">Completed</p>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-blue-500">
            {runningCount}
          </div>
          <p className="text-xs text-gray-400">Running</p>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-gray-400">
            {pendingCount}
          </div>
          <p className="text-xs text-gray-400">Pending</p>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-red-500">
            0
          </div>
          <p className="text-xs text-gray-400">Failed</p>
        </div>
      </div>
    </div>
  )
}

export default AgentPipeline
