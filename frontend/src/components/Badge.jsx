import React from 'react'

const Badge = ({ children, variant = 'secondary', className = '', ...props }) => {
  const baseClasses = 'inline-block px-3 py-1 rounded-full text-sm font-semibold'

  const variantClasses = {
    success: 'bg-success-500 bg-opacity-20 text-success-500',
    warning: 'bg-warning-500 bg-opacity-20 text-warning-500',
    error: 'bg-error-500 bg-opacity-20 text-error-500',
    info: 'bg-info-500 bg-opacity-20 text-info-500',
    secondary: 'bg-dark-700 text-gray-300',
    cyan: 'bg-cyan-400 bg-opacity-20 text-cyan-400',
    purple: 'bg-purple-500 bg-opacity-20 text-purple-500',
  }

  const classes = `${baseClasses} ${variantClasses[variant]} ${className}`

  return (
    <span className={classes} {...props}>
      {children}
    </span>
  )
}

export default Badge
