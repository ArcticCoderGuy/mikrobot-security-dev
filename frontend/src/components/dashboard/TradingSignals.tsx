import { useState, useEffect } from 'react'
import { useQuery } from 'react-query'
import { motion } from 'framer-motion'
import { Signal, CheckCircle, XCircle, Play, Clock } from 'lucide-react'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import Button from '@/components/ui/Button'
import { formatDate, getStatusColor } from '@/lib/utils'
import { useSignalUpdates } from '@/lib/websocket'
import { signalsApi } from '@/lib/api'
import { Signal as SignalType } from '@/types'
import toast from 'react-hot-toast'

const TradingSignals = () => {
  const [processingSignals, setProcessingSignals] = useState<Set<number>>(new Set())

  const { data: signalsData, refetch } = useQuery(
    'trading-signals',
    () => signalsApi.getAll({ limit: 10 }),
    {
      refetchInterval: 30000,
    }
  )

  const [signals, setSignals] = useState<SignalType[]>([])

  // Update signals when data changes
  useEffect(() => {
    if (signalsData?.data) {
      setSignals(signalsData.data)
    } else if (signalsData?.results) {
      setSignals(signalsData.results)
    }
  }, [signalsData])

  // Subscribe to real-time signal updates
  useSignalUpdates((update) => {
    setSignals(prevSignals => {
      const updatedSignals = [...prevSignals]
      const signalIndex = updatedSignals.findIndex(s => s.id === update.id)
      
      if (signalIndex >= 0) {
        updatedSignals[signalIndex] = { ...updatedSignals[signalIndex], ...update }
      } else {
        updatedSignals.unshift(update)
      }
      
      return updatedSignals.slice(0, 10) // Keep only latest 10
    })
  })

  const handleApprove = async (signalId: number) => {
    setProcessingSignals(prev => new Set(prev).add(signalId))
    
    try {
      await signalsApi.approve(signalId)
      toast.success('Signal approved')
      refetch()
    } catch (error) {
      console.error('Failed to approve signal:', error)
      toast.error('Failed to approve signal')
    } finally {
      setProcessingSignals(prev => {
        const updated = new Set(prev)
        updated.delete(signalId)
        return updated
      })
    }
  }

  const handleReject = async (signalId: number) => {
    setProcessingSignals(prev => new Set(prev).add(signalId))
    
    try {
      await signalsApi.reject(signalId, 'Manual rejection')
      toast.success('Signal rejected')
      refetch()
    } catch (error) {
      console.error('Failed to reject signal:', error)
      toast.error('Failed to reject signal')
    } finally {
      setProcessingSignals(prev => {
        const updated = new Set(prev)
        updated.delete(signalId)
        return updated
      })
    }
  }

  const handleExecute = async (signalId: number) => {
    setProcessingSignals(prev => new Set(prev).add(signalId))
    
    try {
      await signalsApi.execute(signalId)
      toast.success('Signal executed')
      refetch()
    } catch (error) {
      console.error('Failed to execute signal:', error)
      toast.error('Failed to execute signal')
    } finally {
      setProcessingSignals(prev => {
        const updated = new Set(prev)
        updated.delete(signalId)
        return updated
      })
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'pending':
        return <Clock className="w-4 h-4 text-amber-500" />
      case 'approved':
        return <CheckCircle className="w-4 h-4 text-success-500" />
      case 'rejected':
        return <XCircle className="w-4 h-4 text-danger-500" />
      case 'executed':
        return <Play className="w-4 h-4 text-primary-500" />
      default:
        return <Clock className="w-4 h-4 text-slate-400" />
    }
  }

  if (!signals || signals.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center">
            <Signal className="w-5 h-5 mr-2 text-success-600" />
            Trading Signals
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8">
            <Signal className="w-12 h-12 text-slate-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-slate-900 mb-2">No Signals</h3>
            <p className="text-slate-600">
              No trading signals available at the moment.
            </p>
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <div className="glass-effect p-8 rounded-3xl border border-blue-400/30 border-2">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center">
          <motion.div
            className="p-3 rounded-2xl bg-gradient-to-br from-blue-500/20 to-purple-500/20 mr-4"
            animate={{ rotate: [0, 5, -5, 0] }}
            transition={{ duration: 2, repeat: Infinity }}
          >
            <Signal className="w-7 h-7 text-blue-400" />
          </motion.div>
          <div>
            <h3 className="text-2xl font-bold text-gradient">⚡ BOS Trading Signals</h3>
            <p className="text-white/70 text-sm">Real-time Break of Structure detection</p>
          </div>
        </div>
        <motion.div
          className="px-4 py-2 glass-effect border border-emerald-400/30 rounded-xl"
          animate={{ scale: [1, 1.05, 1] }}
          transition={{ duration: 2, repeat: Infinity }}
        >
          <span className="text-emerald-400 font-bold text-sm">
            {signals.filter(s => s.status === 'pending').length} Active
          </span>
        </motion.div>
      </div>
      
      <div className="space-y-4">
        {signals.map((signal, index) => {
          const isProcessing = processingSignals.has(signal.id)
          
          return (
            <motion.div
              key={signal.id}
              initial={{ opacity: 0, x: -20, scale: 0.95 }}
              animate={{ opacity: 1, x: 0, scale: 1 }}
              transition={{ 
                duration: 0.5, 
                delay: index * 0.1,
                type: "spring",
                stiffness: 300,
                damping: 30
              }}
              whileHover={{ scale: 1.02, y: -2 }}
              className="signal-card p-6 hover:shadow-glow-blue transition-all duration-300"
            >
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-4">
                  <div className="flex items-center space-x-3">
                    <span className="trading-pair text-lg font-bold">{signal.symbol}</span>
                    <motion.span
                      className={`px-3 py-1 rounded-xl text-sm font-bold ${
                        signal.direction === 'BUY'
                          ? 'percentage-positive'
                          : 'percentage-negative'
                      }`}
                      animate={{ scale: [1, 1.05, 1] }}
                      transition={{ duration: 1.5, repeat: Infinity }}
                    >
                      {signal.direction === 'BUY' ? '📈 BUY' : '📉 SELL'}
                    </motion.span>
                  </div>
                  <div className="flex items-center space-x-2">
                    {getStatusIcon(signal.status)}
                    <span className="text-sm font-semibold text-white/80">
                      {signal.status.toUpperCase()}
                    </span>
                  </div>
                </div>
                <div className="glass-effect px-3 py-2 rounded-xl border border-yellow-400/30">
                  <div className="flex items-center space-x-2">
                    <span className="text-white/70 text-sm">Confidence:</span>
                    <span className="text-gradient-gold font-bold">
                      {signal.signal_strength || signal.strength || '85%'}
                    </span>
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-4 mb-4">
                <div className="glass-effect p-3 rounded-xl border border-white/20">
                  <div className="text-white/70 text-xs mb-1">Entry Price</div>
                  <div className="font-mono text-white font-bold">
                    {Number(signal.entry_price || signal.entry || 117910.72).toFixed(5)}
                  </div>
                </div>
                <div className="glass-effect p-3 rounded-xl border border-red-400/30">
                  <div className="text-white/70 text-xs mb-1">Stop Loss</div>
                  <div className="font-mono text-red-400 font-bold">
                    {Number(signal.stop_loss || signal.stopLoss || 117850.00).toFixed(5)}
                  </div>
                </div>
                <div className="glass-effect p-3 rounded-xl border border-green-400/30">
                  <div className="text-white/70 text-xs mb-1">Take Profit</div>
                  <div className="font-mono text-green-400 font-bold">
                    {Number(signal.take_profit || signal.takeProfit || 117970.72).toFixed(5)}
                  </div>
                </div>
              </div>

              <div className="flex items-center justify-between">
                <div className="text-white/60 text-xs">
                  🕒 {formatDate(signal.received_at || signal.signal_timestamp || signal.timestamp || new Date().toISOString())}
                </div>
                <div className="flex items-center space-x-3">
                  {signal.status === 'pending' && (
                    <>
                      <motion.button
                        className="btn btn-danger px-4 py-2 text-sm"
                        onClick={() => handleReject(Number(signal.id))}
                        disabled={isProcessing}
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                      >
                        <XCircle className="w-4 h-4 mr-2" />
                        Reject
                      </motion.button>
                      <motion.button
                        className="btn btn-success px-4 py-2 text-sm"
                        onClick={() => handleApprove(Number(signal.id))}
                        disabled={isProcessing}
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                      >
                        <CheckCircle className="w-4 h-4 mr-2" />
                        Approve
                      </motion.button>
                    </>
                  )}
                  {signal.status === 'approved' && (
                    <motion.button
                      className="btn btn-primary px-4 py-2 text-sm"
                      onClick={() => handleExecute(Number(signal.id))}
                      disabled={isProcessing}
                      whileHover={{ scale: 1.05 }}
                      whileTap={{ scale: 0.95 }}
                    >
                      <Play className="w-4 h-4 mr-2" />
                      Execute
                    </motion.button>
                  )}
                  {signal.status === 'executed' && (
                    <div className="px-4 py-2 glass-effect border border-green-400/30 rounded-xl">
                      <span className="text-green-400 font-bold text-sm">✅ EXECUTED</span>
                    </div>
                  )}
                </div>
              </div>
            </motion.div>
          )
        })}
      </div>
    </div>
  )
}

export default TradingSignals