import React from 'react'

const Button = ({
  children,
  variant = 'primary',
  size = 'md',
  disabled = false,
  className = '',
  onClick,
  type = 'button',
  ...props
}) => {
  const baseClasses = 'font-semibold rounded-lg transition-all duration-200 active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed focus:outline-offset-2 focus:outline-2 focus:outline-cyan-400'

  const sizeClasses = {
    sm: 'px-4 py-1.5 text-sm',
    md: 'px-6 py-2.5 text-base',
    lg: 'px-8 py-3 text-lg',
  }

  const variantClasses = {
    primary: 'bg-cyan-400 text-dark-900 hover:bg-cyan-500 shadow-md hover:shadow-glow-cyan',
    secondary: 'bg-purple-500 text-white hover:bg-purple-600 shadow-md hover:shadow-glow-purple',
    outline: 'border-2 border-cyan-400 text-cyan-400 hover:bg-cyan-400 hover:text-dark-900',
    danger: 'bg-error-500 text-white hover:bg-error-600 shadow-md',
    ghost: 'text-cyan-400 hover:bg-dark-700 hover:text-cyan-500',
    success: 'bg-success-500 text-white hover:bg-success-600 shadow-md',
  }

  const classes = `${baseClasses} ${sizeClasses[size]} ${variantClasses[variant]} ${className}`

  return (
    <button
      type={type}
      disabled={disabled}
      onClick={onClick}
      className={classes}
      {...props}
    >
      {children}
    </button>
  )
}

export default Button
