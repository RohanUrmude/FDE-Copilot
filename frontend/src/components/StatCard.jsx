import React from 'react'
import { TrendingUp, TrendingDown } from 'lucide-react'

const StatCard = ({
  title,
  value,
  icon: Icon,
  trend,
  trendValue,
  color = 'cyan',
  className = '',
}) => {
  const colorClasses = {
    cyan: 'from-cyan-400 to-cyan-500',
    purple: 'from-purple-500 to-blue-500',
    green: 'from-success-500 to-green-600',
    orange: 'from-warning-500 to-orange-600',
  }

  const isTrendUp = trend === 'up'

  return (
    <div
      className={`list-item bg-dark-800 border border-dark-700 rounded-lg p-6 hover:border-cyan-400 hover:shadow-card-hover transition-all duration-300 ${className}`}
    >
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1">
          <p className="text-gray-400 text-sm mb-2">{title}</p>
          <h3 className="text-3xl font-bold text-gray-100 mb-2">{value}</h3>
          {trendValue && (
            <div className={`flex items-center gap-1 text-sm ${isTrendUp ? 'text-success-500' : 'text-error-500'}`}>
              {isTrendUp ? <TrendingUp size={16} /> : <TrendingDown size={16} />}
              {trendValue}
            </div>
          )}
        </div>
        {Icon && (
          <div className={`p-3 rounded-lg bg-gradient-to-br ${colorClasses[color]}`}>
            <Icon size={24} className="text-white" />
          </div>
        )}
      </div>
    </div>
  )
}

export default StatCard
