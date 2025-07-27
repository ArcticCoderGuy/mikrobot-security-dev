import { useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  Menu,
  Bell,
  Settings,
  User,
  RefreshCw,
  ChevronLeft,
  ChevronRight,
  Activity,
} from 'lucide-react'
import { useQuery } from 'react-query'
import { systemApi, accountApi } from '@/lib/api'
import { cn } from '@/lib/utils'
import StatusIndicator from './ui/StatusIndicator'
import Button from './ui/Button'

interface HeaderProps {
  onMenuClick: () => void
  sidebarCollapsed: boolean
  onToggleSidebar: () => void
}

const Header = ({ onMenuClick, sidebarCollapsed, onToggleSidebar }: HeaderProps) => {
  const [refreshing, setRefreshing] = useState(false)

  const { data: systemStatus, refetch: refetchStatus } = useQuery(
    'system-status',
    systemApi.getStatus,
    {
      refetchInterval: 5000, // Refetch every 5 seconds for live data
      retry: 1,
    }
  )

  const { data: accountBalance, refetch: refetchBalance } = useQuery(
    'account-balance-header',
    accountApi.getBalance,
    {
      refetchInterval: 5000, // Refetch every 5 seconds for live P&L
      retry: 1,
    }
  )

  const handleRefresh = async () => {
    setRefreshing(true)
    try {
      await Promise.all([refetchStatus(), refetchBalance()])
      // Add a small delay for better UX
      setTimeout(() => setRefreshing(false), 1000)
    } catch (error) {
      setRefreshing(false)
    }
  }

  const status = systemStatus?.data

  return (
    <header className="glass-header border-b border-white/20 shadow-2xl sticky top-0 z-40">
      <div className="flex items-center justify-between h-20 px-6 lg:px-8">
        {/* Left section */}
        <div className="flex items-center space-x-6">
          {/* Mobile menu button */}
          <motion.button
            onClick={onMenuClick}
            className="lg:hidden p-2 rounded-xl glass-effect border border-white/20 hover:bg-white/10 transition-all duration-300"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <Menu className="w-6 h-6 text-white" />
          </motion.button>

          {/* Desktop sidebar toggle */}
          <motion.button
            onClick={onToggleSidebar}
            className="hidden lg:flex p-3 rounded-xl glass-effect border border-white/20 hover:bg-white/10 transition-all duration-300"
            whileHover={{ scale: 1.05, rotate: 5 }}
            whileTap={{ scale: 0.95 }}
          >
            {sidebarCollapsed ? (
              <ChevronRight className="w-5 h-5 text-white" />
            ) : (
              <ChevronLeft className="w-5 h-5 text-white" />
            )}
          </motion.button>

          {/* Premium Logo and title */}
          <div className="flex items-center space-x-4">
            <motion.div 
              className="relative w-12 h-12 rounded-2xl flex items-center justify-center"
              animate={{ rotate: [0, 360] }}
              transition={{ duration: 20, repeat: Infinity, ease: "linear" }}
            >
              <div className="absolute inset-0 bg-gradient-to-br from-blue-500 to-purple-600 rounded-2xl animate-pulse-glow"></div>
              <Activity className="relative w-7 h-7 text-white animate-glow" />
            </motion.div>
            <div className="hidden sm:block">
              <h1 className="text-xl font-bold text-gradient">🚀 MikroBot Premium</h1>
              <p className="text-sm text-white/70">Live Trading • Above Robust™</p>
            </div>
          </div>
        </div>

        {/* Center section - Premium System Status */}
        <div className="hidden md:flex items-center space-x-6">
          <div className="flex items-center space-x-4">
            <motion.div
              className="glass-effect px-4 py-2 rounded-xl border border-emerald-400/30"
              whileHover={{ scale: 1.05 }}
            >
              <div className="flex items-center space-x-2">
                <div className="status-online"></div>
                <span className="text-emerald-400 font-semibold text-sm">Django</span>
              </div>
            </motion.div>
            
            <motion.div
              className="glass-effect px-4 py-2 rounded-xl border border-emerald-400/30"
              whileHover={{ scale: 1.05 }}
            >
              <div className="flex items-center space-x-2">
                <div className="status-online"></div>
                <span className="text-emerald-400 font-semibold text-sm">MT5</span>
              </div>
            </motion.div>
            
            <motion.div
              className="glass-effect px-4 py-2 rounded-xl border border-emerald-400/30"
              whileHover={{ scale: 1.05 }}
            >
              <div className="flex items-center space-x-2">
                <div className="status-online"></div>
                <span className="text-emerald-400 font-semibold text-sm">Kafka</span>
              </div>
            </motion.div>
          </div>
        </div>

        {/* Right section - Premium Actions */}
        <div className="flex items-center space-x-4">
          {/* Live P&L Display */}
          <motion.div
            className="hidden sm:flex glass-effect px-4 py-2 rounded-xl border border-green-400/30"
            animate={{ scale: [1, 1.02, 1] }}
            transition={{ duration: 2, repeat: Infinity }}
          >
            <div className="text-center">
              <div className={`font-bold text-sm ${
                (accountBalance?.data?.profit || 0) >= 0 
                  ? 'text-gradient-green' 
                  : 'text-red-400'
              }`}>
                {(accountBalance?.data?.profit || 0) >= 0 ? '+' : ''}
                €{(accountBalance?.data?.profit || 0).toFixed(2)}
              </div>
              <div className="text-white/70 text-xs">
                {accountBalance?.live ? 'LIVE P&L' : 'MOCK'}
              </div>
            </div>
          </motion.div>

          {/* Refresh button */}
          <motion.button
            onClick={handleRefresh}
            disabled={refreshing}
            className="p-3 glass-effect border border-white/20 rounded-xl hover:bg-white/10 transition-all duration-300"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <RefreshCw
              className={cn(
                'w-5 h-5 text-white',
                refreshing && 'animate-spin'
              )}
            />
          </motion.button>

          {/* Notifications */}
          <motion.button
            className="relative p-3 glass-effect border border-white/20 rounded-xl hover:bg-white/10 transition-all duration-300"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <Bell className="w-5 h-5 text-white" />
            <motion.span
              className="absolute -top-1 -right-1 w-5 h-5 bg-gradient-to-r from-red-500 to-pink-500 rounded-full flex items-center justify-center"
              animate={{ scale: [1, 1.2, 1] }}
              transition={{ duration: 1, repeat: Infinity }}
            >
              <span className="text-xs text-white font-bold">1</span>
            </motion.span>
          </motion.button>

          {/* Settings */}
          <motion.div
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <Link
              to="/settings"
              className="p-3 glass-effect border border-white/20 rounded-xl hover:bg-white/10 transition-all duration-300 block"
            >
              <Settings className="w-5 h-5 text-white" />
            </Link>
          </motion.div>

          {/* User menu - Premium */}
          <motion.button
            className="flex items-center space-x-3 p-3 glass-effect border border-white/20 rounded-xl hover:bg-white/10 transition-all duration-300"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-600 rounded-xl flex items-center justify-center">
              <User className="w-4 h-4 text-white" />
            </div>
            <div className="hidden sm:block text-left">
              <div className="text-sm font-semibold text-white">Trader</div>
              <div className="text-xs text-white/70">Account #107033913</div>
            </div>
          </motion.button>
        </div>
      </div>
    </header>
  )
}

export default Header