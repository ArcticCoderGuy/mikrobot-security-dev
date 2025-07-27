import { Link, useLocation } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Home,
  TrendingUp,
  Signal,
  BarChart3,
  Settings,
  X,
  Brain,
  Activity,
  Zap,
  Target,
  Shield,
} from 'lucide-react'
import { cn } from '@/lib/utils'

interface SidebarProps {
  open: boolean
  collapsed: boolean
  onClose: () => void
  onToggleCollapse: () => void
}

const navigation = [
  { name: '🏠 Dashboard', href: '/', icon: Home, glow: 'hover:shadow-glow-blue' },
  { name: '📈 Live Trading', href: '/live', icon: Activity, glow: 'hover:shadow-glow-green' },
  { name: '📊 Trade History', href: '/trades', icon: TrendingUp, glow: 'hover:shadow-glow-blue' },
  { name: '⚡ BOS Signals', href: '/signals', icon: Signal, glow: 'hover:shadow-glow-blue' },
  { name: '📊 Analytics', href: '/analytics', icon: BarChart3, glow: 'hover:shadow-glow-blue' },
  { name: '⚙️ Settings', href: '/settings', icon: Settings, glow: 'hover:shadow-glow-blue' },
]

const Sidebar = ({ open, collapsed, onClose }: SidebarProps) => {
  const location = useLocation()

  const sidebarVariants = {
    open: { x: 0 },
    closed: { x: '-100%' },
  }

  const contentVariants = {
    expanded: { opacity: 1, x: 0 },
    collapsed: { opacity: 0, x: -20 },
  }

  return (
    <>
      {/* Desktop Glass Morphism Sidebar */}
      <div
        className={cn(
          'hidden lg:flex fixed left-0 top-0 z-30 h-full glass-effect border-r border-white/20 shadow-2xl transition-all duration-500',
          collapsed ? 'w-20' : 'w-72'
        )}
      >
        <div className="flex flex-col w-full">
          {/* Premium Logo section */}
          <div className="flex items-center h-20 px-6 border-b border-white/20">
            <motion.div 
              className="relative w-12 h-12 rounded-2xl flex items-center justify-center animate-pulse-glow"
              whileHover={{ scale: 1.1, rotate: 5 }}
              transition={{ type: "spring", stiffness: 400, damping: 10 }}
            >
              <div className="absolute inset-0 bg-gradient-to-br from-blue-500 to-purple-600 rounded-2xl"></div>
              <div className="absolute inset-0 bg-gradient-to-br from-white/20 to-transparent rounded-2xl"></div>
              <Brain className="relative w-7 h-7 text-white animate-glow" />
            </motion.div>
            <AnimatePresence>
              {!collapsed && (
                <motion.div
                  initial="collapsed"
                  animate="expanded"
                  exit="collapsed"
                  variants={contentVariants}
                  transition={{ duration: 0.3 }}
                  className="ml-4"
                >
                  <h2 className="text-xl font-bold text-gradient">🚀 MikroBot</h2>
                  <p className="text-sm text-white/70">Session #14 Success</p>
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          {/* Premium Navigation */}
          <nav className="flex-1 p-6">
            <ul className="space-y-3">
              {navigation.map((item, index) => {
                const isActive = location.pathname === item.href
                return (
                  <motion.li 
                    key={item.name}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.1 }}
                  >
                    <Link
                      to={item.href}
                      className={cn(
                        'group flex items-center px-4 py-3 rounded-xl text-sm font-semibold transition-all duration-300 relative overflow-hidden',
                        isActive
                          ? 'bg-gradient-to-r from-blue-500/20 to-purple-500/20 text-white border border-blue-400/30 shadow-glow-blue'
                          : 'text-white/80 hover:text-white hover:bg-white/10 backdrop-blur-lg border border-white/10',
                        collapsed ? 'justify-center' : 'justify-start',
                        item.glow
                      )}
                    >
                      {/* Active indicator */}
                      {isActive && (
                        <motion.div
                          layoutId="activeTab"
                          className="absolute inset-0 bg-gradient-to-r from-blue-500/10 to-purple-500/10 rounded-xl"
                          initial={false}
                          transition={{ type: "spring", stiffness: 500, damping: 30 }}
                        />
                      )}
                      
                      <motion.div
                        className="relative"
                        whileHover={{ scale: 1.1 }}
                        whileTap={{ scale: 0.95 }}
                      >
                        <item.icon className="w-6 h-6 flex-shrink-0" />
                      </motion.div>
                      
                      <AnimatePresence>
                        {!collapsed && (
                          <motion.span
                            initial="collapsed"
                            animate="expanded"
                            exit="collapsed"
                            variants={contentVariants}
                            transition={{ duration: 0.3 }}
                            className="ml-4 relative"
                          >
                            {item.name}
                          </motion.span>
                        )}
                      </AnimatePresence>

                      {/* Hover glow effect */}
                      <div className="absolute inset-0 rounded-xl opacity-0 group-hover:opacity-100 transition-opacity duration-300 bg-gradient-to-r from-white/5 to-white/10"></div>
                    </Link>
                  </motion.li>
                )
              })}
            </ul>
          </nav>

          {/* Premium Status indicator */}
          <div className="p-6 border-t border-white/20">
            <motion.div
              className={cn(
                'flex items-center px-4 py-3 rounded-xl glass-effect border border-emerald-400/30 shadow-glow-green',
                collapsed ? 'justify-center' : 'justify-start'
              )}
              whileHover={{ scale: 1.02 }}
              transition={{ type: "spring", stiffness: 400, damping: 10 }}
            >
              <motion.div
                animate={{ rotate: 360 }}
                transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
              >
                <Activity className="w-6 h-6 text-emerald-400 flex-shrink-0" />
              </motion.div>
              
              <AnimatePresence>
                {!collapsed && (
                  <motion.div
                    initial="collapsed"
                    animate="expanded"
                    exit="collapsed"
                    variants={contentVariants}
                    transition={{ duration: 0.3 }}
                    className="ml-3"
                  >
                    <p className="text-sm font-bold text-emerald-400">🟢 Above Robust™</p>
                    <p className="text-xs text-white/70">+$21.57 BTCUSD Active</p>
                  </motion.div>
                )}
              </AnimatePresence>
            </motion.div>

            {/* Session #14 Success Badge */}
            <AnimatePresence>
              {!collapsed && (
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  transition={{ delay: 0.2 }}
                  className="mt-4 px-4 py-3 rounded-xl glass-effect border border-yellow-400/30 text-center"
                >
                  <div className="text-gradient-gold font-bold text-sm">🏆 Session #14</div>
                  <div className="text-white/70 text-xs mt-1">First Automated Trade!</div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </div>
      </div>

      {/* Mobile Sidebar */}
      <AnimatePresence>
        {open && (
          <motion.div
            initial="closed"
            animate="open"
            exit="closed"
            variants={sidebarVariants}
            transition={{ type: 'tween', duration: 0.3 }}
            className="fixed left-0 top-0 z-50 h-full w-64 bg-white border-r border-slate-200 shadow-xl lg:hidden"
          >
            <div className="flex flex-col h-full">
              {/* Header */}
              <div className="flex items-center justify-between h-16 px-4 border-b border-slate-200">
                <div className="flex items-center space-x-3">
                  <div className="w-10 h-10 bg-slate-900 rounded-xl flex items-center justify-center">
                    <Brain className="w-6 h-6 text-white" />
                  </div>
                  <div>
                    <h2 className="text-lg font-bold text-slate-900">MikroBot</h2>
                    <p className="text-xs text-slate-500">Session #9</p>
                  </div>
                </div>
                <button
                  onClick={onClose}
                  className="p-2 rounded-lg text-slate-400 hover:text-slate-600 hover:bg-slate-100"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>

              {/* Navigation */}
              <nav className="flex-1 p-4">
                <ul className="space-y-2">
                  {navigation.map((item) => {
                    const isActive = location.pathname === item.href
                    return (
                      <li key={item.name}>
                        <Link
                          to={item.href}
                          onClick={onClose}
                          className={cn(
                            'flex items-center px-3 py-2 rounded-lg text-sm font-medium transition-colors',
                            isActive
                              ? 'bg-primary-50 text-primary-700 border border-primary-200'
                              : 'text-slate-700 hover:bg-slate-100 hover:text-slate-900'
                          )}
                        >
                          <item.icon className="w-5 h-5 mr-3" />
                          {item.name}
                        </Link>
                      </li>
                    )
                  })}
                </ul>
              </nav>

              {/* Status indicator */}
              <div className="p-4 border-t border-slate-200">
                <div className="flex items-center px-3 py-2 rounded-lg bg-success-50 border border-success-200">
                  <Activity className="w-5 h-5 text-success-600 mr-3" />
                  <div>
                    <p className="text-sm font-medium text-success-700">System Online</p>
                    <p className="text-xs text-success-600">All systems operational</p>
                  </div>
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  )
}

export default Sidebar