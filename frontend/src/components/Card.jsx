import React from 'react'

const Card = ({
  children,
  className = '',
  interactive = false,
  accent = false,
  hover = true,
  ...props
}) => {
  let classes = 'bg-dark-800 rounded-lg p-6 border border-dark-700'

  if (hover) {
    classes += ' hover:border-cyan-400 hover:shadow-card-hover transition-all duration-300'
  }

  if (interactive) {
    classes += ' cursor-pointer hover:transform hover:scale-105 hover:-translate-y-1'
  }

  if (accent) {
    classes += ' border-cyan-400 shadow-glow-cyan'
  }

  return (
    <div className={`${classes} ${className}`} {...props}>
      {children}
    </div>
  )
}

export default Card
