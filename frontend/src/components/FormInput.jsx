import React from 'react'

const FormInput = ({
  label,
  placeholder,
  value,
  onChange,
  type = 'text',
  required = false,
  error,
  disabled = false,
  className = '',
  ...props
}) => {
  return (
    <div className="flex flex-col gap-2">
      {label && (
        <label className="text-sm font-semibold text-gray-200">
          {label}
          {required && <span className="text-error-500 ml-1">*</span>}
        </label>
      )}
      <input
        type={type}
        placeholder={placeholder}
        value={value}
        onChange={onChange}
        disabled={disabled}
        className={`input-field ${error ? 'border-error-500 focus:border-error-500' : ''} ${className}`}
        {...props}
      />
      {error && <span className="text-xs text-error-500">{error}</span>}
    </div>
  )
}

export default FormInput
