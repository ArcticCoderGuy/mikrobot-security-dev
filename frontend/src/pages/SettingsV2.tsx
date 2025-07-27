import { useState } from 'react'
import { motion } from 'framer-motion'
import {
  Settings as SettingsIcon,
  Shield,
  Zap,
  Target,
  DollarSign,
  Activity,
  Bell,
  Globe,
  Key,
  Save,
  ChevronRight,
  Info,
  AlertCircle,
  CheckCircle,
  Sliders,
  BarChart3
} from 'lucide-react'

const SettingsV2 = () => {
  const [activeTab, setActiveTab] = useState('trading')
  const [settings, setSettings] = useState({
    // Trading Settings
    riskPerTrade: 1.0,
    maxDailyRisk: 5.0,
    takeProfitMode: 'fibonacci',
    fibonacciLevel: 0.382,
    atrMultiplier: 2.0,
    sessionFilter: ['london', 'newyork'],
    
    // Risk Management
    maxPositions: 3,
    stopLossType: 'atr',
    trailingStop: true,
    breakEvenPips: 20,
    
    // Signal Filters
    minConfidence: 80,
    adxThreshold: 25,
    volumeFilter: true,
    newsFilter: true,
    
    // Notifications
    emailNotifications: true,
    tradeAlerts: true,
    systemAlerts: true,
    performanceReports: 'weekly'
  })

  const tabs = [
    { id: 'trading', label: 'Trading Strategy', icon: Target },
    { id: 'risk', label: 'Risk Management', icon: Shield },
    { id: 'signals', label: 'Signal Filters', icon: Activity },
    { id: 'notifications', label: 'Notifications', icon: Bell },
    { id: 'api', label: 'API & Security', icon: Key }
  ]

  const tradingSessions = [
    { id: 'london', label: 'London', time: '08:00 - 16:00 GMT' },
    { id: 'newyork', label: 'New York', time: '13:00 - 21:00 GMT' },
    { id: 'tokyo', label: 'Tokyo', time: '00:00 - 08:00 GMT' },
    { id: 'sydney', label: 'Sydney', time: '22:00 - 06:00 GMT' }
  ]

  const handleSave = () => {
    console.log('Saving settings:', settings)
    // API call to save settings
  }

  return (
    <div className="p-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-white mb-2">Settings</h1>
        <p className="text-white/60">Configure your MikroBot trading parameters</p>
      </div>

      {/* Tab Navigation */}
      <div className="flex flex-wrap gap-2 mb-8">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center gap-2 px-4 py-2 rounded-xl transition-all duration-300 ${
              activeTab === tab.id
                ? 'bg-blue-500/20 text-blue-400 border border-blue-500/30'
                : 'glass-effect text-white/60 hover:text-white border border-white/10'
            }`}
          >
            <tab.icon className="w-4 h-4" />
            <span className="font-medium">{tab.label}</span>
          </button>
        ))}
      </div>

      {/* Settings Content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Settings Panel */}
        <div className="lg:col-span-2">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
            className="glass-effect p-6 rounded-3xl border border-white/10"
          >
            {/* Trading Strategy Tab */}
            {activeTab === 'trading' && (
              <div className="space-y-6">
                <h2 className="text-2xl font-bold text-white mb-6">Trading Strategy Configuration</h2>

                {/* Risk Per Trade */}
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="text-white font-medium">Risk Per Trade</h3>
                      <p className="text-white/60 text-sm mt-1">Maximum risk percentage per position</p>
                    </div>
                    <div className="flex items-center gap-3">
                      <input
                        type="range"
                        min="0.1"
                        max="2.0"
                        step="0.1"
                        value={settings.riskPerTrade}
                        onChange={(e) => setSettings({...settings, riskPerTrade: parseFloat(e.target.value)})}
                        className="w-32"
                      />
                      <span className="text-white font-mono w-12 text-right">{settings.riskPerTrade}%</span>
                    </div>
                  </div>
                </div>

                {/* Take Profit Strategy */}
                <div className="space-y-4">
                  <h3 className="text-white font-medium">Take Profit Strategy</h3>
                  <div className="grid grid-cols-2 gap-3">
                    {['fibonacci', 'fixed', 'atr', 'trailing'].map((mode) => (
                      <button
                        key={mode}
                        onClick={() => setSettings({...settings, takeProfitMode: mode})}
                        className={`p-3 rounded-xl capitalize transition-all duration-300 ${
                          settings.takeProfitMode === mode
                            ? 'bg-blue-500/20 text-blue-400 border border-blue-500/30'
                            : 'glass-effect text-white/60 hover:text-white border border-white/10'
                        }`}
                      >
                        {mode}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Fibonacci Levels */}
                {settings.takeProfitMode === 'fibonacci' && (
                  <div className="space-y-4">
                    <h3 className="text-white font-medium">Fibonacci Level</h3>
                    <div className="grid grid-cols-4 gap-3">
                      {[0.236, 0.382, 0.5, 0.618].map((level) => (
                        <button
                          key={level}
                          onClick={() => setSettings({...settings, fibonacciLevel: level})}
                          className={`p-3 rounded-xl transition-all duration-300 ${
                            settings.fibonacciLevel === level
                              ? 'bg-purple-500/20 text-purple-400 border border-purple-500/30'
                              : 'glass-effect text-white/60 hover:text-white border border-white/10'
                          }`}
                        >
                          {(level * 100).toFixed(1)}%
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                {/* Trading Sessions */}
                <div className="space-y-4">
                  <h3 className="text-white font-medium">Active Trading Sessions</h3>
                  <div className="grid grid-cols-2 gap-3">
                    {tradingSessions.map((session) => (
                      <button
                        key={session.id}
                        onClick={() => {
                          const sessions = [...settings.sessionFilter]
                          const index = sessions.indexOf(session.id)
                          if (index > -1) {
                            sessions.splice(index, 1)
                          } else {
                            sessions.push(session.id)
                          }
                          setSettings({...settings, sessionFilter: sessions})
                        }}
                        className={`p-4 rounded-xl transition-all duration-300 ${
                          settings.sessionFilter.includes(session.id)
                            ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
                            : 'glass-effect text-white/60 hover:text-white border border-white/10'
                        }`}
                      >
                        <div className="text-left">
                          <div className="font-medium">{session.label}</div>
                          <div className="text-sm opacity-80 mt-1">{session.time}</div>
                        </div>
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* Risk Management Tab */}
            {activeTab === 'risk' && (
              <div className="space-y-6">
                <h2 className="text-2xl font-bold text-white mb-6">Risk Management Settings</h2>

                {/* Max Daily Risk */}
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="text-white font-medium">Max Daily Risk</h3>
                      <p className="text-white/60 text-sm mt-1">Maximum daily drawdown limit</p>
                    </div>
                    <div className="flex items-center gap-3">
                      <input
                        type="range"
                        min="1"
                        max="10"
                        step="0.5"
                        value={settings.maxDailyRisk}
                        onChange={(e) => setSettings({...settings, maxDailyRisk: parseFloat(e.target.value)})}
                        className="w-32"
                      />
                      <span className="text-white font-mono w-12 text-right">{settings.maxDailyRisk}%</span>
                    </div>
                  </div>
                </div>

                {/* Max Positions */}
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="text-white font-medium">Max Concurrent Positions</h3>
                      <p className="text-white/60 text-sm mt-1">Maximum trades open at once</p>
                    </div>
                    <div className="flex gap-2">
                      {[1, 2, 3, 4, 5].map((num) => (
                        <button
                          key={num}
                          onClick={() => setSettings({...settings, maxPositions: num})}
                          className={`w-10 h-10 rounded-xl transition-all duration-300 ${
                            settings.maxPositions === num
                              ? 'bg-blue-500/20 text-blue-400 border border-blue-500/30'
                              : 'glass-effect text-white/60 hover:text-white border border-white/10'
                          }`}
                        >
                          {num}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Stop Loss Type */}
                <div className="space-y-4">
                  <h3 className="text-white font-medium">Stop Loss Strategy</h3>
                  <div className="grid grid-cols-3 gap-3">
                    {['atr', 'fixed', 'percentage'].map((type) => (
                      <button
                        key={type}
                        onClick={() => setSettings({...settings, stopLossType: type})}
                        className={`p-3 rounded-xl capitalize transition-all duration-300 ${
                          settings.stopLossType === type
                            ? 'bg-red-500/20 text-red-400 border border-red-500/30'
                            : 'glass-effect text-white/60 hover:text-white border border-white/10'
                        }`}
                      >
                        {type.toUpperCase()}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Trailing Stop */}
                <div className="flex items-center justify-between p-4 bg-white/5 rounded-xl">
                  <div>
                    <h3 className="text-white font-medium">Trailing Stop</h3>
                    <p className="text-white/60 text-sm mt-1">Move stop loss to breakeven</p>
                  </div>
                  <button
                    onClick={() => setSettings({...settings, trailingStop: !settings.trailingStop})}
                    className={`w-12 h-6 rounded-full transition-all duration-300 ${
                      settings.trailingStop ? 'bg-emerald-500' : 'bg-white/20'
                    }`}
                  >
                    <div className={`w-5 h-5 bg-white rounded-full shadow transition-transform duration-300 ${
                      settings.trailingStop ? 'translate-x-6' : 'translate-x-0.5'
                    }`} />
                  </button>
                </div>
              </div>
            )}

            {/* Signal Filters Tab */}
            {activeTab === 'signals' && (
              <div className="space-y-6">
                <h2 className="text-2xl font-bold text-white mb-6">Signal Filter Configuration</h2>

                {/* Minimum Confidence */}
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="text-white font-medium">Minimum Signal Confidence</h3>
                      <p className="text-white/60 text-sm mt-1">AI confidence threshold for execution</p>
                    </div>
                    <div className="flex items-center gap-3">
                      <input
                        type="range"
                        min="60"
                        max="95"
                        step="5"
                        value={settings.minConfidence}
                        onChange={(e) => setSettings({...settings, minConfidence: parseInt(e.target.value)})}
                        className="w-32"
                      />
                      <span className="text-white font-mono w-12 text-right">{settings.minConfidence}%</span>
                    </div>
                  </div>
                </div>

                {/* ADX Threshold */}
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="text-white font-medium">ADX Trend Strength</h3>
                      <p className="text-white/60 text-sm mt-1">Minimum ADX value for trending market</p>
                    </div>
                    <div className="flex items-center gap-3">
                      <input
                        type="range"
                        min="20"
                        max="40"
                        step="1"
                        value={settings.adxThreshold}
                        onChange={(e) => setSettings({...settings, adxThreshold: parseInt(e.target.value)})}
                        className="w-32"
                      />
                      <span className="text-white font-mono w-12 text-right">{settings.adxThreshold}</span>
                    </div>
                  </div>
                </div>

                {/* Filter Toggles */}
                <div className="space-y-3">
                  <div className="flex items-center justify-between p-4 bg-white/5 rounded-xl">
                    <div>
                      <h3 className="text-white font-medium">Volume Filter</h3>
                      <p className="text-white/60 text-sm mt-1">Require minimum market volume</p>
                    </div>
                    <button
                      onClick={() => setSettings({...settings, volumeFilter: !settings.volumeFilter})}
                      className={`w-12 h-6 rounded-full transition-all duration-300 ${
                        settings.volumeFilter ? 'bg-emerald-500' : 'bg-white/20'
                      }`}
                    >
                      <div className={`w-5 h-5 bg-white rounded-full shadow transition-transform duration-300 ${
                        settings.volumeFilter ? 'translate-x-6' : 'translate-x-0.5'
                      }`} />
                    </button>
                  </div>

                  <div className="flex items-center justify-between p-4 bg-white/5 rounded-xl">
                    <div>
                      <h3 className="text-white font-medium">News Filter</h3>
                      <p className="text-white/60 text-sm mt-1">Avoid trading during high-impact news</p>
                    </div>
                    <button
                      onClick={() => setSettings({...settings, newsFilter: !settings.newsFilter})}
                      className={`w-12 h-6 rounded-full transition-all duration-300 ${
                        settings.newsFilter ? 'bg-emerald-500' : 'bg-white/20'
                      }`}
                    >
                      <div className={`w-5 h-5 bg-white rounded-full shadow transition-transform duration-300 ${
                        settings.newsFilter ? 'translate-x-6' : 'translate-x-0.5'
                      }`} />
                    </button>
                  </div>
                </div>
              </div>
            )}
          </motion.div>
        </div>

        {/* Side Panel */}
        <div className="space-y-6">
          {/* Above Robust™ Status */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.1 }}
            className="glass-effect p-6 rounded-3xl border border-amber-500/20"
          >
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-bold text-white">Above Robust™ Status</h3>
              <Shield className="w-5 h-5 text-amber-400" />
            </div>
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-white/60">Quality Score</span>
                <span className="text-amber-400 font-bold">Cp/Cpk ≥ 3.0</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-white/60">FTMO Compliance</span>
                <CheckCircle className="w-5 h-5 text-emerald-400" />
              </div>
              <div className="flex items-center justify-between">
                <span className="text-white/60">Risk Management</span>
                <CheckCircle className="w-5 h-5 text-emerald-400" />
              </div>
              <div className="flex items-center justify-between">
                <span className="text-white/60">AI Validation</span>
                <CheckCircle className="w-5 h-5 text-emerald-400" />
              </div>
            </div>
          </motion.div>

          {/* Quick Stats */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.2 }}
            className="glass-effect p-6 rounded-3xl border border-white/10"
          >
            <h3 className="text-lg font-bold text-white mb-4">Configuration Impact</h3>
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-white/60">Est. Monthly Return</span>
                <span className="text-emerald-400 font-bold">+12-18%</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-white/60">Max Drawdown</span>
                <span className="text-white font-bold">{settings.maxDailyRisk}%</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-white/60">Win Rate Target</span>
                <span className="text-white font-bold">65-75%</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-white/60">Risk/Reward</span>
                <span className="text-white font-bold">1:1.5-2.0</span>
              </div>
            </div>
          </motion.div>

          {/* Save Button */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.3 }}
          >
            <button
              onClick={handleSave}
              className="w-full py-4 bg-gradient-to-r from-blue-600 to-purple-600 rounded-2xl font-semibold text-white hover:from-blue-500 hover:to-purple-500 transition-all duration-300 transform hover:scale-105 flex items-center justify-center gap-2"
            >
              <Save className="w-5 h-5" />
              Save Configuration
            </button>
          </motion.div>
        </div>
      </div>
    </div>
  )
}

export default SettingsV2