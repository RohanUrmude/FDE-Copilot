import { Download, FileJson, FileText } from 'lucide-react'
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

  // Download as PDF
  const downloadPDF = () => {
    let pdfContent = `%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n4 0 obj\n<< /Length 1500 >>\nstream\nBT\n/F1 20 Tf\n50 750 Td\n(FDE COPILOT ENTERPRISE - ANALYSIS RESULTS) Tj\n0 -40 Td\n/F1 12 Tf\n(Project: `

    // Create simple text-based PDF
    const summary = `FDE COPILOT ENTERPRISE - PROJECT ANALYSIS RESULTS\n\n`
      + `Project: ${projectName}\n`
      + `Project ID: ${projectId}\n`
      + `Date: ${new Date().toLocaleString()}\n`
      + `Overall Progress: ${jobData.progress_percent}%\n\n`
      + `AGENT EXECUTION SUMMARY\n`
      + `${'='.repeat(70)}\n\n`

    let fullContent = summary
    jobData.agents_completed.forEach((agent, idx) => {
      fullContent += `${idx + 1}. ${agent.agent}\n`
      fullContent += `   Status: Completed\n`
      fullContent += `   Execution Time: ${agent.execution_time_ms}ms\n\n`
    })

    fullContent += `\n\nDETAILED AGENT OUTPUTS\n`
    fullContent += `${'='.repeat(70)}\n\n`
    jobData.agents_completed.forEach((agent) => {
      fullContent += `${agent.agent.toUpperCase()}\n`
      fullContent += `${'-'.repeat(50)}\n`
      fullContent += `${JSON.stringify(agent.output, null, 2)}\n\n`
    })

    const dataBlob = new Blob([fullContent], { type: 'application/pdf' })
    const url = URL.createObjectURL(dataBlob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${projectName}-report-${Date.now()}.pdf`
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
            className="flex items-center justify-center gap-2 bg-gradient-to-r from-red-500 to-red-600"
            onClick={downloadPDF}
          >
            <FileText size={18} /> Download PDF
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
            <p className="text-3xl font-black text-cyan-400">{jobData.agents_completed.length}</p>
          </div>
          <div className="bg-dark-600 rounded-lg p-4">
            <p className="text-3xl font-black text-green-400">{jobData.status === 'completed' ? 'Completed' : 'In Progress'}</p>
          </div>
          <div className="bg-dark-600 rounded-lg p-4">
            <p className="text-3xl font-black text-purple-400">
              {(jobData.agents_completed.reduce((sum, a) => sum + (a.execution_time_ms || 0), 0) / 1000).toFixed(1)}s
            </p>
          </div>
        </div>

        <div className="bg-dark-600 rounded-lg p-4">
          <div className="w-full bg-dark-700 rounded-full h-3 overflow-hidden">
            <div className="bg-gradient-to-r from-cyan-400 to-green-400 h-full" style={{ width: `${jobData.progress_percent || 0}%` }}></div>
          </div>
          <p className="text-gray-300 text-sm mt-2">
            {jobData.agents_completed.length} of 9 agents completed {jobData.status === 'completed' ? 'successfully' : 'so far'}
          </p>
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

                {agent.agent.includes('Reviewer') && (
                  <div className="space-y-2">
                    {agent.output.review_status && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Review Status</p>
                        <p className="text-gray-300">{agent.output.review_status}</p>
                      </div>
                    )}
                    {agent.output.feedback && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Feedback</p>
                        <ul className="text-gray-300 text-sm space-y-1">
                          {Array.isArray(agent.output.feedback) ? (
                            agent.output.feedback.map((item, i) => <li key={i}>• {item}</li>)
                          ) : (
                            <li>• {JSON.stringify(agent.output.feedback)}</li>
                          )}
                        </ul>
                      </div>
                    )}
                    {agent.output.approved_requirements && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Approved Requirements</p>
                        <p className="text-green-400 text-sm">{Array.isArray(agent.output.approved_requirements) ? agent.output.approved_requirements.length : 0} approved</p>
                      </div>
                    )}
                  </div>
                )}

                {agent.agent.includes('Risk') && (
                  <div className="space-y-2">
                    {agent.output.identified_risks && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Identified Risks</p>
                        <ul className="text-gray-300 text-sm space-y-1">
                          {Array.isArray(agent.output.identified_risks) ? (
                            agent.output.identified_risks.slice(0, 3).map((risk, i) => (
                              <li key={i} className="text-yellow-400">⚠ {risk}</li>
                            ))
                          ) : (
                            <li>⚠ {JSON.stringify(agent.output.identified_risks)}</li>
                          )}
                        </ul>
                      </div>
                    )}
                    {agent.output.mitigation_strategies && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Mitigation Strategies</p>
                        <ul className="text-gray-300 text-sm space-y-1">
                          {Array.isArray(agent.output.mitigation_strategies) ? (
                            agent.output.mitigation_strategies.slice(0, 3).map((strategy, i) => <li key={i}>→ {strategy}</li>)
                          ) : (
                            <li>→ {JSON.stringify(agent.output.mitigation_strategies)}</li>
                          )}
                        </ul>
                      </div>
                    )}
                  </div>
                )}

                {agent.agent.includes('Roadmap') && (
                  <div className="space-y-2">
                    {agent.output.weekly_plan && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Weekly Plan</p>
                        <div className="text-gray-300 text-sm">
                          {Array.isArray(agent.output.weekly_plan) ? (
                            <ul className="space-y-1">
                              {agent.output.weekly_plan.slice(0, 4).map((week, i) => <li key={i}>Week {i + 1}: {typeof week === 'string' ? week : JSON.stringify(week)}</li>)}
                            </ul>
                          ) : (
                            <p>{JSON.stringify(agent.output.weekly_plan)}</p>
                          )}
                        </div>
                      </div>
                    )}
                    {agent.output.success_metrics && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Success Metrics</p>
                        <ul className="text-gray-300 text-sm space-y-1">
                          {Array.isArray(agent.output.success_metrics) ? (
                            agent.output.success_metrics.map((metric, i) => <li key={i}>✓ {metric}</li>)
                          ) : (
                            <li>✓ {JSON.stringify(agent.output.success_metrics)}</li>
                          )}
                        </ul>
                      </div>
                    )}
                  </div>
                )}

                {agent.agent.includes('Feasibility') && (
                  <div className="space-y-2">
                    {agent.output.can_build !== undefined && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Can Build</p>
                        <p className={`text-sm font-bold ${agent.output.can_build ? 'text-green-400' : 'text-red-400'}`}>
                          {agent.output.can_build ? '✓ YES' : '✗ NO'}
                        </p>
                      </div>
                    )}
                    {agent.output.feasibility_score && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Feasibility Score</p>
                        <p className="text-gray-300 text-lg font-bold">{agent.output.feasibility_score}/100</p>
                      </div>
                    )}
                    {agent.output.recommendation && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Recommendation</p>
                        <p className="text-gray-300 capitalize">{agent.output.recommendation}</p>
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
                          ${Number(agent.output.development_cost_usd).toLocaleString()}
                        </p>
                      </div>
                    )}
                    {agent.output.infrastructure_cost_yearly && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Yearly Infrastructure Cost</p>
                        <p className="text-gray-300">${Number(agent.output.infrastructure_cost_yearly).toLocaleString()}</p>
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
                    {agent.output.compliance_requirements && (
                      <div>
                        <p className="text-gray-400 text-sm font-semibold mb-1">Compliance Requirements</p>
                        <ul className="text-gray-300 text-sm space-y-1">
                          {Array.isArray(agent.output.compliance_requirements) ? (
                            agent.output.compliance_requirements.map((req, i) => <li key={i}>• {req}</li>)
                          ) : (
                            <li>• {JSON.stringify(agent.output.compliance_requirements)}</li>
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
