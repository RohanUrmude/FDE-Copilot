import React from 'react'
import { AlertCircle, CheckCircle, AlertTriangle, Info, X } from 'lucide-react'

const Alert = ({
  children,
  variant = 'info',
  title,
  onClose,
  dismissible = true,
  className = '',
  ...props
}) => {
  const baseClasses = 'p-4 rounded-lg border-l-4 flex gap-3 animate-fade-in-up'

  const variantClasses = {
    success: 'bg-success-500 bg-opacity-10 border-success-500 text-success-500',
    error: 'bg-error-500 bg-opacity-10 border-error-500 text-error-500',
    warning: 'bg-warning-500 bg-opacity-10 border-warning-500 text-warning-500',
    info: 'bg-info-500 bg-opacity-10 border-info-500 text-info-500',
  }

  const icons = {
    success: <CheckCircle size={20} className="flex-shrink-0 mt-0.5" />,
    error: <AlertCircle size={20} className="flex-shrink-0 mt-0.5" />,
    warning: <AlertTriangle size={20} className="flex-shrink-0 mt-0.5" />,
    info: <Info size={20} className="flex-shrink-0 mt-0.5" />,
  }

  const classes = `${baseClasses} ${variantClasses[variant]} ${className}`

  return (
    <div className={classes} {...props}>
      <div className="flex-shrink-0">{icons[variant]}</div>
      <div className="flex-1">
        {title && <div className="font-semibold mb-1">{title}</div>}
        <div className="text-sm">{children}</div>
      </div>
      {dismissible && (
        <button
          onClick={onClose}
          className="flex-shrink-0 hover:opacity-75 transition-opacity"
          aria-label="Close alert"
        >
          <X size={18} />
        </button>
      )}
    </div>
  )
}

export default Alert
