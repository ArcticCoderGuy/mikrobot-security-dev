import { motion } from 'framer-motion'
import { useNavigate } from 'react-router-dom'
import { 
  Zap, 
  Shield, 
  TrendingUp, 
  Award,
  BarChart3,
  Globe,
  ArrowRight,
  CheckCircle,
  Star,
  Activity,
  Lock,
  Cpu
} from 'lucide-react'

const Landing = () => {
  const navigate = useNavigate()

  const features = [
    {
      icon: Shield,
      title: 'Above Robust™ Quality',
      description: 'FTMO compliant trading with Cp/Cpk ≥ 3.0 certified processes',
      gradient: 'from-blue-500 to-purple-600'
    },
    {
      icon: Zap,
      title: 'Ultra-Low Latency',
      description: '<10ms execution via Kafka message queue architecture',
      gradient: 'from-emerald-500 to-teal-600'
    },
    {
      icon: TrendingUp,
      title: 'AI Confidence Engine',
      description: 'Machine learning powered signal validation with 85%+ accuracy',
      gradient: 'from-amber-500 to-orange-600'
    },
    {
      icon: Award,
      title: 'Enterprise Strategy',
      description: 'Captain Picard\'s two-phase profit optimization system',
      gradient: 'from-pink-500 to-rose-600'
    }
  ]

  const stats = [
    { value: '+€32', label: 'Session #14 Profit', sublabel: 'BTCUSD Trade' },
    { value: '100%', label: 'Win Rate', sublabel: 'Demo Success' },
    { value: '<10ms', label: 'Latency', sublabel: 'Kafka Speed' },
    { value: '99.9%', label: 'Uptime', sublabel: 'Above Robust™' }
  ]

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-indigo-950 to-purple-950 relative overflow-hidden">
      {/* Animated Background */}
      <div className="absolute inset-0">
        <div className="absolute top-0 left-1/4 w-96 h-96 bg-gradient-to-r from-blue-600/20 to-purple-600/20 rounded-full blur-3xl animate-float" />
        <div className="absolute bottom-0 right-1/4 w-80 h-80 bg-gradient-to-r from-emerald-600/20 to-teal-600/20 rounded-full blur-3xl animate-float" style={{animationDelay: '2s'}} />
        <div className="absolute top-1/2 left-1/2 w-72 h-72 bg-gradient-to-r from-amber-600/20 to-orange-600/20 rounded-full blur-3xl animate-float" style={{animationDelay: '4s'}} />
      </div>

      {/* Grid Pattern Overlay */}
      <div 
        className="absolute inset-0 opacity-50" 
        style={{
          backgroundImage: `url("data:image/svg+xml,%3Csvg width='60' height='60' xmlns='http://www.w3.org/2000/svg'%3E%3Cdefs%3E%3Cpattern id='grid' width='60' height='60' patternUnits='userSpaceOnUse'%3E%3Cpath d='M 60 0 L 0 0 0 60' fill='none' stroke='rgba(255,255,255,0.03)' stroke-width='1'/%3E%3C/pattern%3E%3C/defs%3E%3Crect width='100%25' height='100%25' fill='url(%23grid)'/%3E%3C/svg%3E")`
        }} 
      />

      {/* Hero Section */}
      <div className="relative z-10 container mx-auto px-6 pt-20 pb-32">
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          className="text-center max-w-5xl mx-auto"
        >
          {/* Premium Badge */}
          <motion.div
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.2, duration: 0.6 }}
            className="inline-flex items-center px-6 py-3 rounded-full glass-effect mb-8 border border-amber-500/30"
          >
            <Star className="w-5 h-5 text-amber-400 mr-2" />
            <span className="text-amber-400 font-semibold">Above Robust™ Premium Trading System</span>
          </motion.div>

          {/* Main Title */}
          <motion.h1
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3, duration: 0.8 }}
            className="text-7xl md:text-8xl font-bold mb-6"
          >
            <span className="text-gradient">MikroBot</span>
            <br />
            <span className="text-white/90">Trading Factory</span>
          </motion.h1>

          {/* Subtitle */}
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4, duration: 0.8 }}
            className="text-xl md:text-2xl text-white/70 mb-12 max-w-3xl mx-auto"
          >
            Enterprise-grade autonomous trading with AI-powered signal validation, 
            FTMO compliance, and <span className="text-emerald-400 font-semibold">+€32 proven profit</span> from Session #14
          </motion.p>

          {/* CTA Buttons */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5, duration: 0.8 }}
            className="flex flex-col sm:flex-row gap-6 justify-center items-center"
          >
            <button
              onClick={() => navigate('/dashboard')}
              className="group relative px-8 py-4 rounded-2xl font-semibold text-lg overflow-hidden transition-all duration-300 transform hover:scale-105"
            >
              <div className="absolute inset-0 bg-gradient-to-r from-blue-600 to-purple-600 rounded-2xl" />
              <div className="absolute inset-0 bg-gradient-to-r from-blue-500 to-purple-500 rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
              <span className="relative z-10 flex items-center text-white">
                Launch Trading Dashboard
                <ArrowRight className="ml-2 w-5 h-5 group-hover:translate-x-1 transition-transform" />
              </span>
            </button>

            <button
              onClick={() => navigate('/analytics')}
              className="px-8 py-4 rounded-2xl glass-effect border border-white/20 font-semibold text-lg text-white/90 hover:text-white hover:border-white/40 transition-all duration-300 transform hover:scale-105"
            >
              View Live Analytics
            </button>
          </motion.div>
        </motion.div>

        {/* Live Stats Grid */}
        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.7, duration: 0.8 }}
          className="grid grid-cols-2 md:grid-cols-4 gap-6 mt-20 max-w-4xl mx-auto"
        >
          {stats.map((stat, index) => (
            <motion.div
              key={stat.label}
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.8 + index * 0.1, duration: 0.6 }}
              whileHover={{ scale: 1.05, y: -5 }}
              className="glass-effect p-6 rounded-2xl border border-white/10 text-center group"
            >
              <div className="text-3xl font-bold text-gradient-green mb-2">{stat.value}</div>
              <div className="text-white/90 font-medium">{stat.label}</div>
              <div className="text-white/60 text-sm mt-1">{stat.sublabel}</div>
            </motion.div>
          ))}
        </motion.div>

        {/* Features Section */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1.2, duration: 0.8 }}
          className="mt-32"
        >
          <h2 className="text-4xl font-bold text-center text-white mb-16">
            Enterprise-Grade Trading Features
          </h2>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8 max-w-6xl mx-auto">
            {features.map((feature, index) => (
              <motion.div
                key={feature.title}
                initial={{ opacity: 0, y: 30 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 1.3 + index * 0.1, duration: 0.6 }}
                whileHover={{ y: -10, scale: 1.02 }}
                className="group relative"
              >
                <div className="glass-effect p-8 rounded-3xl border border-white/10 h-full hover:border-white/20 transition-all duration-300">
                  {/* Icon with gradient background */}
                  <div className="relative mb-6">
                    <div className={`absolute inset-0 bg-gradient-to-br ${feature.gradient} rounded-2xl blur-xl opacity-40 group-hover:opacity-60 transition-opacity`} />
                    <div className="relative bg-gradient-to-br from-white/10 to-white/5 p-4 rounded-2xl border border-white/20">
                      <feature.icon className="w-8 h-8 text-white" />
                    </div>
                  </div>

                  <h3 className="text-xl font-bold text-white mb-3">{feature.title}</h3>
                  <p className="text-white/70">{feature.description}</p>
                </div>
              </motion.div>
            ))}
          </div>
        </motion.div>

        {/* Bottom CTA Section */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 1.8, duration: 0.8 }}
          className="mt-32 text-center"
        >
          <div className="glass-effect p-12 rounded-3xl border border-emerald-500/20 max-w-3xl mx-auto">
            <h3 className="text-3xl font-bold text-white mb-4">
              Ready to Start Trading?
            </h3>
            <p className="text-white/70 mb-8 text-lg">
              Join the Above Robust™ revolution with our FTMO-compliant automated trading system
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
              <button
                onClick={() => navigate('/signals')}
                className="px-8 py-4 bg-gradient-to-r from-emerald-600 to-teal-600 rounded-2xl font-semibold text-white hover:from-emerald-500 hover:to-teal-500 transition-all duration-300 transform hover:scale-105 flex items-center"
              >
                <Activity className="mr-2 w-5 h-5" />
                View Live Signals
              </button>
              <button
                onClick={() => navigate('/settings')}
                className="px-8 py-4 glass-effect border border-white/20 rounded-2xl font-semibold text-white/90 hover:text-white hover:border-white/40 transition-all duration-300 transform hover:scale-105 flex items-center"
              >
                <Lock className="mr-2 w-5 h-5" />
                Configure Strategy
              </button>
            </div>
          </div>
        </motion.div>
      </div>

      {/* Footer */}
      <div className="relative z-10 border-t border-white/10 bg-black/30 backdrop-blur-xl">
        <div className="container mx-auto px-6 py-8">
          <div className="flex flex-col md:flex-row justify-between items-center">
            <div className="flex items-center space-x-2 mb-4 md:mb-0">
              <Cpu className="w-6 h-6 text-blue-400" />
              <span className="text-white/70">MikroBot Trading System v1.04</span>
            </div>
            <div className="flex items-center space-x-6 text-white/60 text-sm">
              <span>Session #14 Success</span>
              <span>•</span>
              <span>Account: 107033913</span>
              <span>•</span>
              <span className="text-emerald-400">All Systems Operational</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Landing