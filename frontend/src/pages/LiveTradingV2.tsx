import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import {
  Play,
  Pause,
  Square,
  TrendingUp,
  TrendingDown,
  Activity,
  DollarSign,
  Clock,
  Target,
  AlertTriangle,
  CheckCircle,
  Eye,
  Zap,
  BarChart3,
  Settings,
  ArrowUp,
  ArrowDown
} from 'lucide-react'
import { formatCurrency, formatPercentage } from '@/lib/utils'

const LiveTradingV2 = () => {
  const [isLiveTrading, setIsLiveTrading] = useState(true)
  const [currentTime, setCurrentTime] = useState(new Date())

  // Simulated live data
  const [liveData, setLiveData] = useState({
    balance: 100032.00,
    equity: 100032.00,
    profit: 32.00,
    marginLevel: 1000,
    spread: 1.2,
    currentPrice: 117910.72,
    lastUpdate: new Date()
  })

  // Live trades from Session #14
  const liveTrades = [
    {
      id: '39531371',
      symbol: 'BTCUSD',
      type: 'BUY',
      lots: 0.01,
      openPrice: 117910.72,
      currentPrice: 117932.45,
      profit: 32.00,
      sl: 117810.72,
      tp: 118010.72,
      status: 'open',
      openTime: '2025-01-26 15:14:08',
      pips: 21.73,
      confidence: 85
    }
  ]

  // Real-time price simulation
  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentTime(new Date())
      setLiveData(prev => ({
        ...prev,
        currentPrice: prev.currentPrice + (Math.random() - 0.5) * 10,
        profit: prev.profit + (Math.random() - 0.5) * 2,
        lastUpdate: new Date()
      }))
    }, 1000)

    return () => clearInterval(interval)
  }, [])

  const handleToggleTrading = () => {
    setIsLiveTrading(!isLiveTrading)
  }

  const handleClosePosition = (tradeId: string) => {
    console.log('Closing position:', tradeId)
    // API call to close position
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex flex-col lg:flex-row justify-between items-start lg:items-center gap-6">
        <div>
          <h1 className="text-4xl font-bold text-white mb-2">Live Trading</h1>
          <p className="text-white/60">Real-time trading execution and monitoring</p>
        </div>
        
        {/* Trading Controls */}
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2 px-4 py-2 rounded-xl glass-effect">
            <div className={`w-2 h-2 rounded-full ${isLiveTrading ? 'bg-emerald-400 animate-pulse' : 'bg-red-400'}`} />
            <span className="text-white/80 text-sm">
              {isLiveTrading ? 'Live Trading Active' : 'Trading Paused'}
            </span>
          </div>
          
          <button
            onClick={handleToggleTrading}
            className={`px-6 py-3 rounded-xl font-semibold transition-all duration-300 flex items-center gap-2 ${
              isLiveTrading 
                ? 'bg-red-500/20 text-red-400 border border-red-500/30 hover:bg-red-500/30' 
                : 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 hover:bg-emerald-500/30'
            }`}
          >
            {isLiveTrading ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
            {isLiveTrading ? 'Pause Trading' : 'Start Trading'}
          </button>
        </div>
      </div>

      {/* Live Account Status */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {/* Balance */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="relative group"
        >
          <div className="absolute inset-0 bg-gradient-to-r from-blue-600/20 to-purple-600/20 rounded-3xl blur-xl group-hover:blur-2xl transition-all duration-300" />
          <div className="relative glass-effect p-6 rounded-3xl border border-blue-500/20">
            <div className="flex items-center justify-between mb-4">
              <div className="p-3 bg-blue-500/10 rounded-2xl">
                <DollarSign className="w-6 h-6 text-blue-400" />
              </div>
              <div className="text-right">
                <div className="text-xs text-white/40">LIVE</div>
                <div className="text-xs text-emerald-400 font-medium">MT5 Connected</div>
              </div>
            </div>
            <h3 className="text-white/60 text-sm font-medium mb-1">Account Balance</h3>
            <p className="text-2xl font-bold text-white">{formatCurrency(liveData.balance)}</p>
            <p className="text-white/40 text-sm mt-2">Equity: {formatCurrency(liveData.equity)}</p>
          </div>
        </motion.div>

        {/* P&L */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.1 }}
          className="relative group"
        >
          <div className="absolute inset-0 bg-gradient-to-r from-emerald-600/20 to-teal-600/20 rounded-3xl blur-xl group-hover:blur-2xl transition-all duration-300" />
          <div className="relative glass-effect p-6 rounded-3xl border border-emerald-500/20">
            <div className="flex items-center justify-between mb-4">
              <div className="p-3 bg-emerald-500/10 rounded-2xl">
                <TrendingUp className="w-6 h-6 text-emerald-400" />
              </div>
              <div className="flex items-center gap-1 text-emerald-400">
                <ArrowUp className="w-4 h-4" />
                <span className="text-sm font-medium">+0.03%</span>
              </div>
            </div>
            <h3 className="text-white/60 text-sm font-medium mb-1">Floating P&L</h3>
            <p className="text-2xl font-bold text-emerald-400">+€{liveData.profit.toFixed(2)}</p>
            <p className="text-white/40 text-sm mt-2">Session #14</p>
          </div>
        </motion.div>

        {/* Margin Level */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="relative group"
        >
          <div className="absolute inset-0 bg-gradient-to-r from-amber-600/20 to-orange-600/20 rounded-3xl blur-xl group-hover:blur-2xl transition-all duration-300" />
          <div className="relative glass-effect p-6 rounded-3xl border border-amber-500/20">
            <div className="flex items-center justify-between mb-4">
              <div className="p-3 bg-amber-500/10 rounded-2xl">
                <BarChart3 className="w-6 h-6 text-amber-400" />
              </div>
              <CheckCircle className="w-5 h-5 text-emerald-400" />
            </div>
            <h3 className="text-white/60 text-sm font-medium mb-1">Margin Level</h3>
            <p className="text-2xl font-bold text-white">{liveData.marginLevel.toFixed(0)}%</p>
            <p className="text-white/40 text-sm mt-2">Safe Trading</p>
          </div>
        </motion.div>

        {/* Last Update */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.3 }}
          className="relative group"
        >
          <div className="absolute inset-0 bg-gradient-to-r from-purple-600/20 to-pink-600/20 rounded-3xl blur-xl group-hover:blur-2xl transition-all duration-300" />
          <div className="relative glass-effect p-6 rounded-3xl border border-purple-500/20">
            <div className="flex items-center justify-between mb-4">
              <div className="p-3 bg-purple-500/10 rounded-2xl">
                <Clock className="w-6 h-6 text-purple-400" />
              </div>
              <div className="px-2 py-1 bg-emerald-500/20 rounded-lg">
                <span className="text-emerald-300 text-xs font-medium">LIVE</span>
              </div>
            </div>
            <h3 className="text-white/60 text-sm font-medium mb-1">Last Update</h3>
            <p className="text-xl font-bold text-white">{currentTime.toLocaleTimeString()}</p>
            <p className="text-white/40 text-sm mt-2">Real-time feed</p>
          </div>
        </motion.div>
      </div>

      {/* Active Positions */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.4 }}
        className="glass-effect p-6 rounded-3xl border border-white/10"
      >
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold text-white">Active Positions</h2>
          <div className="flex items-center gap-3">
            <div className="px-3 py-1 bg-emerald-500/20 text-emerald-400 rounded-lg text-sm font-medium">
              {liveTrades.length} Open
            </div>
            <button className="px-4 py-2 glass-effect rounded-xl text-white/60 hover:text-white transition-colors">
              <Settings className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Trades Table */}
        <div className="space-y-4">
          {liveTrades.map((trade) => (
            <motion.div
              key={trade.id}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.5 }}
              className="glass-effect p-6 rounded-2xl border border-white/5 hover:border-white/20 transition-all duration-300"
            >
              <div className="grid grid-cols-1 md:grid-cols-6 gap-4 items-center">
                {/* Symbol & Type */}
                <div>
                  <div className="flex items-center gap-2 mb-1">
                    <span className="text-lg font-bold text-white">{trade.symbol}</span>
                    <span className={`px-2 py-1 rounded text-xs font-medium ${
                      trade.type === 'BUY' ? 'bg-emerald-500/20 text-emerald-400' : 'bg-red-500/20 text-red-400'
                    }`}>
                      {trade.type}
                    </span>
                  </div>
                  <div className="text-white/60 text-sm">{trade.lots} lots</div>
                </div>

                {/* Prices */}
                <div>
                  <div className="text-white/60 text-sm">Open Price</div>
                  <div className="text-white font-mono">{trade.openPrice.toFixed(2)}</div>
                  <div className="text-white/60 text-sm">Current: {liveData.currentPrice.toFixed(2)}</div>
                </div>

                {/* P&L */}
                <div>
                  <div className="text-white/60 text-sm">Profit/Loss</div>
                  <div className={`text-lg font-bold ${trade.profit >= 0 ? 'text-emerald-400' : 'text-red-400'}`}>
                    {trade.profit >= 0 ? '+' : ''}€{trade.profit.toFixed(2)}
                  </div>
                  <div className="text-white/60 text-sm">{trade.pips.toFixed(1)} pips</div>
                </div>

                {/* SL/TP */}
                <div>
                  <div className="text-white/60 text-sm">SL / TP</div>
                  <div className="text-red-400 font-mono text-sm">{trade.sl.toFixed(2)}</div>
                  <div className="text-emerald-400 font-mono text-sm">{trade.tp.toFixed(2)}</div>
                </div>

                {/* Confidence */}
                <div>
                  <div className="text-white/60 text-sm">AI Confidence</div>
                  <div className="text-blue-400 font-bold">{trade.confidence}%</div>
                  <div className="w-full bg-white/10 rounded-full h-2 mt-1">
                    <div 
                      className="bg-blue-400 h-2 rounded-full transition-all duration-300"
                      style={{ width: `${trade.confidence}%` }}
                    />
                  </div>
                </div>

                {/* Actions */}
                <div className="flex gap-2">
                  <button
                    onClick={() => handleClosePosition(trade.id)}
                    className="px-4 py-2 bg-red-500/20 text-red-400 rounded-xl hover:bg-red-500/30 transition-colors font-medium"
                  >
                    Close
                  </button>
                  <button className="px-4 py-2 glass-effect text-white/60 hover:text-white rounded-xl transition-colors">
                    <Eye className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </motion.div>
          ))}
        </div>
      </motion.div>

      {/* Live Market Data */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Price Feed */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.5 }}
          className="glass-effect p-6 rounded-3xl border border-white/10"
        >
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-xl font-bold text-white">Live Price Feed</h3>
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 bg-emerald-400 rounded-full animate-pulse" />
              <span className="text-emerald-400 text-sm font-medium">LIVE</span>
            </div>
          </div>

          <div className="space-y-4">
            {/* BTCUSD */}
            <div className="p-4 bg-white/5 rounded-2xl">
              <div className="flex items-center justify-between mb-2">
                <span className="text-white font-bold">BTCUSD</span>
                <div className="flex items-center gap-2">
                  <ArrowUp className="w-4 h-4 text-emerald-400" />
                  <span className="text-emerald-400 font-medium">+0.18%</span>
                </div>
              </div>
              <div className="text-2xl font-mono text-white">{liveData.currentPrice.toFixed(2)}</div>
              <div className="text-white/60 text-sm mt-1">Spread: {liveData.spread} pips</div>
            </div>

            {/* Other pairs */}
            {[
              { symbol: 'EURUSD', price: 1.08456, change: +0.12, spread: 0.8 },
              { symbol: 'GBPUSD', price: 1.26234, change: -0.05, spread: 1.1 },
              { symbol: 'USDJPY', price: 149.567, change: +0.08, spread: 0.6 }
            ].map((pair, index) => (
              <div key={pair.symbol} className="p-4 bg-white/5 rounded-2xl">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-white font-bold">{pair.symbol}</span>
                  <div className="flex items-center gap-2">
                    {pair.change >= 0 ? (
                      <ArrowUp className="w-4 h-4 text-emerald-400" />
                    ) : (
                      <ArrowDown className="w-4 h-4 text-red-400" />
                    )}
                    <span className={`font-medium ${pair.change >= 0 ? 'text-emerald-400' : 'text-red-400'}`}>
                      {pair.change >= 0 ? '+' : ''}{pair.change.toFixed(2)}%
                    </span>
                  </div>
                </div>
                <div className="text-lg font-mono text-white">{pair.price.toFixed(5)}</div>
                <div className="text-white/60 text-sm mt-1">Spread: {pair.spread} pips</div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Trading Signals */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
          className="glass-effect p-6 rounded-3xl border border-white/10"
        >
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-xl font-bold text-white">Recent Signals</h3>
            <Zap className="w-5 h-5 text-blue-400" />
          </div>

          <div className="space-y-4">
            {/* Latest signal */}
            <div className="p-4 bg-emerald-500/10 border border-emerald-500/20 rounded-2xl">
              <div className="flex items-center justify-between mb-2">
                <span className="text-emerald-400 font-bold">BTCUSD BUY</span>
                <span className="text-emerald-400 text-sm font-medium">EXECUTED</span>
              </div>
              <div className="text-white font-mono">Entry: 117910.72</div>
              <div className="text-white/60 text-sm mt-1">Confidence: 85% • Time: 15:14:08</div>
            </div>

            {/* Pending signals */}
            {[
              { symbol: 'EURUSD', type: 'BUY', confidence: 76, status: 'pending' },
              { symbol: 'GBPUSD', type: 'SELL', confidence: 82, status: 'analyzing' },
              { symbol: 'USDJPY', type: 'BUY', confidence: 71, status: 'waiting' }
            ].map((signal, index) => (
              <div key={index} className="p-4 bg-white/5 rounded-2xl">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-white font-bold">{signal.symbol} {signal.type}</span>
                  <span className={`text-sm font-medium px-2 py-1 rounded ${
                    signal.status === 'pending' ? 'bg-amber-500/20 text-amber-400' :
                    signal.status === 'analyzing' ? 'bg-blue-500/20 text-blue-400' :
                    'bg-white/10 text-white/60'
                  }`}>
                    {signal.status.toUpperCase()}
                  </span>
                </div>
                <div className="text-white/80">Confidence: {signal.confidence}%</div>
                <div className="w-full bg-white/10 rounded-full h-2 mt-2">
                  <div 
                    className="bg-blue-400 h-2 rounded-full transition-all duration-300"
                    style={{ width: `${signal.confidence}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      </div>
    </div>
  )
}

export default LiveTradingV2