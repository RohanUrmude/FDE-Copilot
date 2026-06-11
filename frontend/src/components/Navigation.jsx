import { Link, useLocation } from 'react-router-dom'
import { Zap, Menu, X, Bell, User } from 'lucide-react'
import { useState } from 'react'
import Button from './Button'

export default function Navigation() {
  const location = useLocation()
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)

  const isActive = (path) => location.pathname === path

  const navLinks = [
    { path: '/', label: 'Home' },
    { path: '/dashboard', label: 'Dashboard' },
  ]

  return (
    <nav className="sticky top-0 z-50 bg-dark-800 border-b border-dark-700 backdrop-blur-md bg-opacity-95">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
        <div className="flex items-center justify-between">
          {/* Logo */}
          <Link to="/" className="flex items-center gap-3 hover:opacity-90 transition-all group">
            <div className="p-2.5 bg-gradient-to-br from-cyan-400 to-blue-500 rounded-lg group-hover:shadow-2xl group-hover:shadow-cyan-500/50 transition-all duration-300 group-hover:scale-110">
              <Zap className="w-6 h-6 text-dark-900 font-bold" />
            </div>
            <div className="hidden sm:block">
              <div className="text-3xl md:text-4xl font-black bg-gradient-to-r from-cyan-400 via-blue-400 to-purple-400 bg-clip-text text-transparent leading-tight">FDE Copilot</div>
              <div className="text-xs text-cyan-400 font-semibold tracking-widest">ENTERPRISE</div>
            </div>
            <span className="text-3xl font-black bg-gradient-to-r from-cyan-400 to-blue-400 bg-clip-text text-transparent sm:hidden">FDE</span>
          </Link>

          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center gap-8">
            {navLinks.map(({ path, label }) => (
              <Link
                key={path}
                to={path}
                className={`relative font-medium transition-colors duration-200 ${
                  isActive(path) ? 'text-cyan-400' : 'text-gray-300 hover:text-cyan-400'
                }`}
              >
                {label}
                {isActive(path) && (
                  <span className="absolute bottom-0 left-0 right-0 h-0.5 bg-gradient-to-r from-cyan-400 to-cyan-500 animate-fade-in-up"></span>
                )}
              </Link>
            ))}
          </div>

          {/* Right Actions */}
          <div className="flex items-center gap-4">
            {/* Notifications */}
            <button className="relative p-2 text-gray-400 hover:text-cyan-400 transition-colors group hidden sm:block">
              <Bell size={20} />
              <span className="absolute top-1 right-1 w-2 h-2 bg-warning-500 rounded-full animate-pulse-fast"></span>
            </button>

            {/* Sign In Button */}
            <Button variant="primary" size="md" className="hidden sm:block">
              Sign In
            </Button>

            {/* Mobile Menu Button */}
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="md:hidden p-2 text-gray-400 hover:text-cyan-400 transition-colors"
              aria-label="Toggle menu"
            >
              {mobileMenuOpen ? <X size={24} /> : <Menu size={24} />}
            </button>
          </div>
        </div>

        {/* Mobile Navigation */}
        {mobileMenuOpen && (
          <div className="md:hidden mt-4 pt-4 border-t border-dark-700 space-y-3 animate-slide-in-down">
            {navLinks.map(({ path, label }) => (
              <Link
                key={path}
                to={path}
                onClick={() => setMobileMenuOpen(false)}
                className={`block px-3 py-2 rounded-lg transition-colors ${
                  isActive(path)
                    ? 'bg-cyan-400 bg-opacity-10 text-cyan-400 font-semibold'
                    : 'text-gray-300 hover:text-cyan-400 hover:bg-dark-700'
                }`}
              >
                {label}
              </Link>
            ))}
            <Button variant="primary" size="md" className="w-full mt-4">
              Sign In
            </Button>
          </div>
        )}
      </div>
    </nav>
  )
}
