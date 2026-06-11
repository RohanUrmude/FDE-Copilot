import { ArrowRight, Cpu, Database, Code, Shield, Sparkles, Rocket } from 'lucide-react'
import { Link } from 'react-router-dom'
import { useState, useEffect } from 'react'
import Button from '../components/Button'

export default function Home() {
  const [hoveredFeature, setHoveredFeature] = useState(null)

  const features = [
    { icon: Cpu, title: '9 AI Agents', desc: 'Intelligent orchestration for complete analysis', color: 'cyan' },
    { icon: Database, title: 'Enterprise DB', desc: 'Scalable PostgreSQL infrastructure', color: 'purple' },
    { icon: Code, title: 'REST API', desc: 'Production-ready endpoints', color: 'blue' },
    { icon: Shield, title: 'Security', desc: 'OWASP Top 10 compliance', color: 'green' },
  ]

  return (
    <main className="container-custom overflow-hidden">
      {/* Hero Section - Minimalist Professional */}
      <section className="relative pt-12 md:pt-16 pb-24 md:pb-32 space-y-10 text-center min-h-screen flex flex-col justify-center">
        {/* Animated Background Elements */}
        <div className="absolute inset-0 overflow-hidden pointer-events-none">
          <div className="absolute -top-40 -left-40 w-96 h-96 bg-cyan-500 rounded-full mix-blend-multiply filter blur-3xl opacity-15 animate-blob"></div>
          <div className="absolute top-1/2 -right-40 w-96 h-96 bg-purple-500 rounded-full mix-blend-multiply filter blur-3xl opacity-15 animate-blob animation-delay-2000"></div>
          <div className="absolute -bottom-40 left-1/3 w-96 h-96 bg-blue-500 rounded-full mix-blend-multiply filter blur-3xl opacity-15 animate-blob animation-delay-4000"></div>
        </div>

        <div className="relative z-10 space-y-8 max-w-5xl mx-auto">
          {/* Badge */}
          <div className="inline-block animate-fade-in-down">
            <div className="px-5 py-2.5 bg-gradient-to-r from-cyan-400/20 to-blue-400/20 border border-cyan-400/50 rounded-full text-cyan-300 text-sm font-semibold flex items-center gap-2">
              <Sparkles size={16} className="animate-spin-slow" />
              Powered by Vertex AI
            </div>
          </div>

          {/* Main Headline */}
          <div className="space-y-6 animate-fade-in-up animation-delay-200">
            <h1 className="text-6xl md:text-7xl lg:text-8xl font-black leading-tight tracking-tight">
              <span className="block bg-gradient-to-r from-cyan-400 via-blue-400 to-purple-400 bg-clip-text text-transparent">
                AI-Powered
              </span>
              <span className="block bg-gradient-to-r from-purple-400 via-pink-400 to-red-400 bg-clip-text text-transparent">
                Solution Engineering
              </span>
            </h1>
          </div>

          {/* Subheading */}
          <div className="animate-fade-in-up animation-delay-400">
            <p className="text-2xl md:text-3xl text-gray-300 max-w-3xl mx-auto leading-relaxed font-light">
              Transform transcripts into <span className="text-cyan-300 font-semibold">production-ready plans</span> in minutes with <span className="text-purple-300 font-semibold">9 intelligent agents</span>
            </p>
          </div>

          {/* CTA Button */}
          <div className="flex flex-col sm:flex-row gap-4 justify-center pt-4 animate-fade-in-up animation-delay-600">
            <Link to="/dashboard" className="group">
              <Button variant="primary" size="lg" className="flex items-center justify-center gap-3 w-full sm:w-auto px-8 py-4 text-lg bg-gradient-to-r from-cyan-400 to-blue-500 hover:from-cyan-300 hover:to-blue-400 shadow-2xl shadow-cyan-500/50 hover:shadow-cyan-500/80 transition-all duration-300 font-bold rounded-xl">
                <span>Get Started</span>
                <ArrowRight size={24} className="group-hover:translate-x-1 transition-transform" />
              </Button>
            </Link>
          </div>
        </div>

        {/* Scroll Indicator */}
        <div className="absolute bottom-10 left-1/2 transform -translate-x-1/2 animate-bounce z-20">
          <div className="w-6 h-10 border-2 border-cyan-400 rounded-full flex items-center justify-center">
            <div className="w-1 h-2 bg-cyan-400 rounded-full animate-ping"></div>
          </div>
        </div>
      </section>

      {/* Features Grid - Clean & Professional */}
      <section className="py-24 md:py-32 space-y-16">
        <div className="text-center space-y-6 animate-fade-in-up">
          <h2 className="text-5xl md:text-6xl font-black bg-gradient-to-r from-cyan-400 to-purple-400 bg-clip-text text-transparent">
            Core Capabilities
          </h2>
          <p className="text-xl text-gray-400 max-w-2xl mx-auto">Enterprise-grade features built for production</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {features.map((feature, i) => (
            <div
              key={i}
              onMouseEnter={() => setHoveredFeature(i)}
              onMouseLeave={() => setHoveredFeature(null)}
              className="group rounded-xl p-8 bg-gradient-to-br from-dark-700 to-dark-800 border-2 border-dark-600 hover:border-cyan-400 transition-all duration-500 cursor-pointer hover:scale-105 hover:shadow-2xl hover:shadow-cyan-500/20 animate-fade-in-up"
              style={{ animationDelay: `${i * 80}ms` }}
            >
              <div className={`w-14 h-14 rounded-lg bg-gradient-to-br from-${feature.color}-400 to-${feature.color}-600 flex items-center justify-center mb-6 group-hover:scale-125 group-hover:shadow-2xl transition-all duration-300 shadow-lg`}>
                <feature.icon size={28} className="text-white" />
              </div>
              <h3 className="text-xl font-bold text-gray-100 mb-2">{feature.title}</h3>
              <p className="text-gray-400 text-sm leading-relaxed">{feature.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Final CTA - Powerful & Clean */}
      <section className="py-24 md:py-32">
        <div className="relative rounded-3xl overflow-hidden">
          {/* Animated Background */}
          <div className="absolute inset-0 bg-gradient-to-br from-cyan-500/20 via-purple-500/20 to-blue-500/20 blur-2xl"></div>
          <div className="absolute inset-0 bg-gradient-to-br from-dark-800 to-dark-900 border border-cyan-400/40"></div>

          {/* Content */}
          <div className="relative p-12 md:p-24 text-center space-y-10">
            <h2 className="text-5xl md:text-7xl font-black bg-gradient-to-r from-cyan-300 via-purple-300 to-blue-300 bg-clip-text text-transparent leading-tight">
              Experience the Future of Solution Engineering
            </h2>

            <p className="text-xl text-gray-300 max-w-2xl mx-auto font-light">
              Join leading enterprises accelerating solution engineering with AI
            </p>

            <div className="flex justify-center pt-4">
              <Link to="/dashboard">
                <Button variant="primary" size="lg" className="flex items-center justify-center gap-3 px-10 py-4 text-lg bg-gradient-to-r from-cyan-400 to-blue-500 shadow-2xl shadow-cyan-500/60 hover:shadow-cyan-500/90 hover:scale-105 transition-all duration-300 font-bold rounded-xl">
                  <Rocket size={24} />
                  Start Building Now
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </section>
    </main>
  )
}
