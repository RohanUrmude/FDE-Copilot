import { Download, FileJson, FileText, BarChart3 } from 'lucide-react'
import Button from './Button'

export default function FormattedResults({ jobData, projectName, projectId }) {
  if (!jobData?.agents_completed) return null

  // Download as JSON
  const downloadJSON = () => {
    const dataStr = JSON.stringify(jobData, null, 2)
    const dataBlob = new Blob([dataStr], { type: 'application/json' })
    const url = URL.createObjectURL(dataBlob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${projectName}-results-${Date.now()}.json`
    link.click()
  }

  // Download as CSV
  const downloadCSV = () => {
    let csv = 'Agent Number,Agent Name,Status,Execution Time (ms),Completed At\n'
    jobData.agents_completed.forEach((agent) => {
      csv += `${agent.stage},"${agent.agent}","completed",${agent.execution_time_ms},${new Date().toISOString()}\n`
    })
    const dataBlob = new Blob([csv], { type: 'text/csv' })
    const url = URL.createObjectURL(dataBlob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${projectName}-results-${Date.now()}.csv`
    link.click()
  }

  // Download as TXT Summary
  const downloadSummary = () => {
    let summary = `FDE COPILOT ENTERPRISE - PROJECT ANALYSIS RESULTS\n`
    summary += `${'='.repeat(70)}\n\n`
    summary += `Project: ${projectName}\n`
    summary += `Project ID: ${projectId}\n`
    summary += `Completion Date: ${new Date().toLocaleString()}\n`
    summary += `Overall Progress: ${jobData.progress_percent}%\n\n`

    summary += `AGENT EXECUTION SUMMARY\n`
    summary += `${'='.repeat(70)}\n\n`

    jobData.agents_completed.forEach((agent, idx) => {
      summary += `${idx + 1}. ${agent.agent.toUpperCase()}\n`
      summary += `   Status: Completed\n`
      summary += `   Execution Time: ${agent.execution_time_ms}ms\n`
      summary += `\n`
    })

    summary += `\nDETAILED AGENT OUTPUTS\n`
    summary += `${'='.repeat(70)}\n\n`

    jobData.agents_completed.forEach((agent) => {
      summary += `\n${agent.agent.toUpperCase()}\n`
      summary += `${'─'.repeat(50)}\n`
      summary += `${JSON.stringify(agent.output, null, 2)}\n`
    })

    const dataBlob = new Blob([summary], { type: 'text/plain' })
    const url = URL.createObjectURL(dataBlob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${projectName}-summary-${Date.now()}.txt`
    link.click()
  }

  return (
    <div className="space-y-8">
      {/* Download Buttons */}
      <div className="bg-dark-700 rounded-lg p-6 space-y-4">
        <h3 className="text-lg font-bold text-gray-100 flex items-center gap-2">
          <Download size={20} /> Download Results
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          <Button
            variant="secondary"
            className="flex items-center justify-center gap-2 bg-gradient-to-r from-blue-500 to-blue-600"
            onClick={downloadJSON}
          >
            <FileJson size={18} /> Download JSON
          </Button>
          <Button
            variant="secondary"
            className="flex items-center justify-center gap-2 bg-gradient-to-r from-green-500 to-green-600"
            onClick={downloadCSV}
          >
            <BarChart3 size={18} /> Download CSV
          </Button>
          <Button
            variant="secondary"
            className="flex items-center justify-center gap-2 bg-gradient-to-r from-purple-500 to-purple-600"
            onClick={downloadSummary}
          >
            <FileText size={18} /> Download Summary
          </Button>
        </div>
      </div>

      {/* Executive Summary */}
      <div className="bg-gradient-to-br from-dark-700 to-dark-800 rounded-lg p-8 border border-cyan-400/30 space-y-6">
        <h3 className="text-2xl font-bold text-gray-100">Executive Summary</h3>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-dark-600 rounded-lg p-4">
            <p className="text-gray-400 text-sm uppercase tracking-wide">Total Agents</p>
            <p className="text-3xl font-black text-cyan-400">{jobData.agents_completed.length}</p>
          </div>
          <div className="bg-dark-600 rounded-lg p-4">
            <p className="text-gray-400 text-sm uppercase tracking-wide">Status</p>
            <p className="text-3xl font-black text-green-400">Completed</p>
          </div>
          <div className="bg-dark-600 rounded-lg p-4">
            <p className="text-gray-400 text-sm uppercase tracking-wide">Total Time</p>
            <p className="text-3xl font-black text-purple-400">
              {(jobData.agents_completed.reduce((sum, a) => sum + (a.execution_time_ms || 0), 0) / 1000).toFixed(1)}s
            </p>
          </div>
        </div>

        <div className="bg-dark-600 rounded-lg p-4">
          <p className="text-gray-400 text-sm uppercase tracking-wide mb-3">Analysis Completion</p>
          <div className="w-full bg-dark-700 rounded-full h-3 overflow-hidden">
            <div className="bg-gradient-to-r from-cyan-400 to-green-400 h-full" style={{ width: '100%' }}></div>
          </div>
          <p className="text-gray-300 text-sm mt-2">All 9 agents completed successfully</p>
        </div>
      </div>

      {/* Formatted Agent Results */}
      <div className="space-y-6">
        <h3 className="text-2xl font-bold text-gray-100">Detailed Agent Analysis</h3>

        {jobData.agents_completed.map((agent, idx) => (
          <div key={idx} className="bg-dark-700 rounded-lg p-6 border border-dark-600 hover:border-cyan-400/50 transition-colors">
            {/* Agent Header */}
            <div className="flex items-start justify-between mb-4 pb-4 border-b border-dark-600">
              <div>
                <div className="flex items-center gap-3 mb-2">
                  <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-cyan-400 to-blue-500 flex items-center justify-center text-white font-bold">
                    {agent.stage}
                  </div>
                  <h4 className="text-xl font-bold text-gray-100">{agent.agent}</h4>
                </div>
              </div>
              <div className="text-right">
                <p className="text-2xl font-black text-green-400">✓</p>
                <p className="text-xs text-gray-400">{agent.execution_time_ms}ms</p>
              </div>
            </div>

            {/* Agent Details */}
            {agent.output && (
              <div className="space-y-3">
                {/* Extract and display key information based on agent type */}
                {agent.agent.includes('Discovery') && (
                  <div className="space-y-2">
                    {agent.output.business_goal && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Business Goal</p>
                        <p className="text-gray-300">{agent.output.business_goal}</p>
                      </div>
                    )}
                    {agent.output.current_problem && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Current Problem</p>
                        <p className="text-gray-300">{agent.output.current_problem}</p>
                      </div>
                    )}
                    {agent.output.expected_outcome && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Expected Outcome</p>
                        <p className="text-gray-300">{agent.output.expected_outcome}</p>
                      </div>
                    )}
                  </div>
                )}

                {agent.agent.includes('Requirements') && !agent.agent.includes('Reviewer') && (
                  <div className="space-y-2">
                    {agent.output.functional_requirements && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Functional Requirements</p>
                        <ul className="text-gray-300 text-sm space-y-1">
                          {Array.isArray(agent.output.functional_requirements) ? (
                            agent.output.functional_requirements.map((req, i) => <li key={i}>• {req}</li>)
                          ) : (
                            <li>• {JSON.stringify(agent.output.functional_requirements)}</li>
                          )}
                        </ul>
                      </div>
                    )}
                    {agent.output.estimated_effort_weeks && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Estimated Effort</p>
                        <p className="text-gray-300">{agent.output.estimated_effort_weeks} weeks</p>
                      </div>
                    )}
                  </div>
                )}

                {agent.agent.includes('Architect') && (
                  <div className="space-y-2">
                    {agent.output.technology_stack && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Technology Stack</p>
                        <div className="flex flex-wrap gap-2">
                          {Array.isArray(agent.output.technology_stack) ? (
                            agent.output.technology_stack.map((tech, i) => (
                              <span key={i} className="px-2 py-1 bg-blue-500/20 text-blue-300 text-xs rounded-lg">
                                {tech}
                              </span>
                            ))
                          ) : (
                            <span className="px-2 py-1 bg-blue-500/20 text-blue-300 text-xs rounded-lg">
                              {JSON.stringify(agent.output.technology_stack)}
                            </span>
                          )}
                        </div>
                      </div>
                    )}
                  </div>
                )}

                {agent.agent.includes('Cost') && (
                  <div className="space-y-2">
                    {agent.output.development_cost_usd && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Development Cost</p>
                        <p className="text-gray-300 text-lg font-bold text-green-400">
                          ${agent.output.development_cost_usd}
                        </p>
                      </div>
                    )}
                    {agent.output.estimated_roi_months && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">ROI Timeline</p>
                        <p className="text-gray-300">{agent.output.estimated_roi_months} months</p>
                      </div>
                    )}
                  </div>
                )}

                {agent.agent.includes('Security') && (
                  <div className="space-y-2">
                    {agent.output.overall_security_score && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Security Score</p>
                        <p className="text-gray-300 text-lg font-bold">{agent.output.overall_security_score}/100</p>
                      </div>
                    )}
                    {agent.output.identified_threats && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Key Threats</p>
                        <ul className="text-gray-300 text-sm space-y-1">
                          {Array.isArray(agent.output.identified_threats) ? (
                            agent.output.identified_threats.slice(0, 3).map((threat, i) => (
                              <li key={i} className="text-yellow-400">⚠ {threat}</li>
                            ))
                          ) : (
                            <li>⚠ {JSON.stringify(agent.output.identified_threats)}</li>
                          )}
                        </ul>
                      </div>
                    )}
                  </div>
                )}

                {/* Full JSON fallback */}
                <div className="mt-4 pt-4 border-t border-dark-600">
                  <details className="cursor-pointer">
                    <summary className="text-gray-400 text-sm font-semibold hover:text-cyan-400">
                      View Full JSON Output
                    </summary>
                    <pre className="mt-2 bg-dark-800 p-3 rounded text-xs text-gray-300 font-mono overflow-auto max-h-64">
                      {JSON.stringify(agent.output, null, 2)}
                    </pre>
                  </details>
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
