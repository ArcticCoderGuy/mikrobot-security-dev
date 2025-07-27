import { useEffect } from 'react'
import { Routes, Route } from 'react-router-dom'
import { useWebSocket } from './lib/websocket'
import Layout from './components/Layout'
import Landing from './pages/Landing'
import PremiumDashboard from './pages/PremiumDashboard'
import PremiumDashboardV2 from './pages/PremiumDashboardV2'
import Trades from './pages/Trades'
import Signals from './pages/Signals'
import Analytics from './pages/Analytics'
import Settings from './pages/Settings'
import SettingsV2 from './pages/SettingsV2'
import { LiveTrading } from './pages/LiveTrading'
import LiveTradingV2 from './pages/LiveTradingV2'
import NotFound from './pages/NotFound'

function App() {
  // Initialize WebSocket connection for real-time updates
  const { isConnected } = useWebSocket('/ws/dashboard/')

  useEffect(() => {
    console.log('🚀 MikroBot Premium Trading System - Glass Morphism UI Active')
    console.log('📡 WebSocket Status:', isConnected() ? 'Connected' : 'Connecting...')
    console.log('💎 Session #14 Profit Data: +€32 BTCUSD (Live Account 107033913)')
  }, [isConnected])

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-purple-900 relative overflow-hidden">
      {/* Animated Background */}
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_50%,rgba(120,119,198,0.3),rgba(255,255,255,0))]"></div>
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_20%_80%,rgba(76,175,80,0.2),rgba(255,255,255,0))]"></div>
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_80%_20%,rgba(255,193,7,0.2),rgba(255,255,255,0))]"></div>
      
      {/* Floating geometric shapes */}
      <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-gradient-to-r from-blue-500/20 to-purple-500/20 rounded-full blur-3xl animate-pulse"></div>
      <div className="absolute bottom-1/4 right-1/4 w-80 h-80 bg-gradient-to-r from-green-500/20 to-blue-500/20 rounded-full blur-3xl animate-pulse delay-1000"></div>
      <div className="absolute top-1/2 right-1/3 w-64 h-64 bg-gradient-to-r from-yellow-500/20 to-red-500/20 rounded-full blur-3xl animate-pulse delay-2000"></div>
      
      {/* Content */}
      <div className="relative z-10">
        <Routes>
          {/* Landing page without layout */}
          <Route path="/landing" element={<Landing />} />
          
          {/* Main app with layout */}
          <Route path="/" element={<Layout />}>
            <Route index element={<PremiumDashboardV2 />} />
            <Route path="dashboard" element={<PremiumDashboardV2 />} />
            <Route path="trades" element={<Trades />} />
            <Route path="signals" element={<Signals />} />
            <Route path="analytics" element={<Analytics />} />
            <Route path="live" element={<LiveTradingV2 />} />
            <Route path="settings" element={<SettingsV2 />} />
            <Route path="*" element={<NotFound />} />
          </Route>
        </Routes>
      </div>
    </div>
  )
}

export default App