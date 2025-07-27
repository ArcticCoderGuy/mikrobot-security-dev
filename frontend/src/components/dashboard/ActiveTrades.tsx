import { useState } from 'react'
import { motion } from 'framer-motion'
import { TrendingUp, TrendingDown, X, Clock } from 'lucide-react'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import Button from '@/components/ui/Button'
import { formatCurrency, formatDate, getProfitColor, calculatePips, formatPips } from '@/lib/utils'
import { useTradeUpdates } from '@/lib/websocket'
import { Trade } from '@/types'
import { tradesApi } from '@/lib/api'
import toast from 'react-hot-toast'

interface ActiveTradesProps {
  trades: Trade[]
}

const ActiveTrades = ({ trades: initialTrades }: ActiveTradesProps) => {
  const [trades, setTrades] = useState(initialTrades)
  const [closingTrades, setClosingTrades] = useState<Set<number>>(new Set())

  // Subscribe to real-time trade updates
  useTradeUpdates((update) => {
    setTrades(prevTrades => {
      const updatedTrades = [...prevTrades]
      const tradeIndex = updatedTrades.findIndex(t => t.id === update.id)
      
      if (tradeIndex >= 0) {
        if (update.status === 'closed') {
          // Remove closed trade
          updatedTrades.splice(tradeIndex, 1)
        } else {
          // Update existing trade
          updatedTrades[tradeIndex] = { ...updatedTrades[tradeIndex], ...update }
        }
      } else if (update.status === 'opened') {
        // Add new trade
        updatedTrades.unshift(update)
      }
      
      return updatedTrades
    })
  })

  const handleCloseTrade = async (tradeId: number) => {
    setClosingTrades(prev => new Set(prev).add(tradeId))
    
    try {
      await tradesApi.close(tradeId)
      toast.success('Trade closed successfully')
    } catch (error) {
      console.error('Failed to close trade:', error)
      toast.error('Failed to close trade')
      setClosingTrades(prev => {
        const updated = new Set(prev)
        updated.delete(tradeId)
        return updated
      })
    }
  }

  const handleCloseAll = async () => {
    try {
      const result = await tradesApi.closeAll()
      toast.success(`Closed ${result.data.closed} trades`)
    } catch (error) {
      console.error('Failed to close all trades:', error)
      toast.error('Failed to close all trades')
    }
  }

  if (trades.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center">
            <TrendingUp className="w-5 h-5 mr-2 text-primary-600" />
            Active Trades
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-12">
            <TrendingUp className="w-12 h-12 text-slate-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-slate-900 mb-2">No Active Trades</h3>
            <p className="text-slate-600 mb-4">
              You don't have any open positions at the moment.
            </p>
            <Button variant="primary">Open New Trade</Button>
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle className="flex items-center">
            <TrendingUp className="w-5 h-5 mr-2 text-primary-600" />
            Active Trades
            <span className="ml-2 px-2 py-1 bg-primary-100 text-primary-700 text-xs font-medium rounded-full">
              {trades.length}
            </span>
          </CardTitle>
          <Button
            variant="danger"
            size="sm"
            onClick={handleCloseAll}
            disabled={trades.length === 0}
          >
            Close All
          </Button>
        </div>
      </CardHeader>
      <CardContent className="p-0">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-slate-50 border-b border-slate-200">
              <tr>
                <th className="text-left py-3 px-6 font-medium text-slate-700">Symbol</th>
                <th className="text-left py-3 px-6 font-medium text-slate-700">Type</th>
                <th className="text-left py-3 px-6 font-medium text-slate-700">Volume</th>
                <th className="text-left py-3 px-6 font-medium text-slate-700">Open Price</th>
                <th className="text-left py-3 px-6 font-medium text-slate-700">Current</th>
                <th className="text-left py-3 px-6 font-medium text-slate-700">Pips</th>
                <th className="text-left py-3 px-6 font-medium text-slate-700">Profit</th>
                <th className="text-left py-3 px-6 font-medium text-slate-700">Time</th>
                <th className="text-right py-3 px-6 font-medium text-slate-700">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {trades.map((trade, index) => {
                const openPrice = trade.price_open || trade.openPrice || 0
                const currentPrice = trade.price_current || trade.currentPrice || openPrice
                const tradeId = trade.ticket || trade.id || index
                const pips = calculatePips(openPrice, currentPrice, trade.symbol)
                const isClosing = closingTrades.has(tradeId)
                
                return (
                  <motion.tr
                    key={tradeId}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.3, delay: index * 0.05 }}
                    className="hover:bg-slate-50 transition-colors"
                  >
                    <td className="py-4 px-6">
                      <div className="font-bold text-slate-900">{trade.symbol}</div>
                    </td>
                    <td className="py-4 px-6">
                      <span
                        className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                          trade.type === 'BUY'
                            ? 'bg-success-100 text-success-800'
                            : 'bg-danger-100 text-danger-800'
                        }`}
                      >
                        {trade.type === 'BUY' ? (
                          <TrendingUp className="w-3 h-3 mr-1" />
                        ) : (
                          <TrendingDown className="w-3 h-3 mr-1" />
                        )}
                        {trade.type}
                      </span>
                    </td>
                    <td className="py-4 px-6 text-slate-700 number-counter">{trade.volume}</td>
                    <td className="py-4 px-6 text-slate-700 number-counter">{openPrice.toFixed(5)}</td>
                    <td className="py-4 px-6 text-slate-700 number-counter">{currentPrice.toFixed(5)}</td>
                    <td className="py-4 px-6">
                      <span className={`number-counter ${getProfitColor(
                        trade.type === 'BUY' 
                          ? currentPrice - openPrice
                          : openPrice - currentPrice
                      )}`}>
                        {formatPips(pips)}
                      </span>
                    </td>
                    <td className="py-4 px-6">
                      <span className={`font-semibold number-counter ${getProfitColor(trade.profit)}`}>
                        {formatCurrency(trade.profit)}
                      </span>
                    </td>
                    <td className="py-4 px-6 text-slate-600">
                      <div className="flex items-center text-sm">
                        <Clock className="w-3 h-3 mr-1" />
                        {trade.time 
                          ? formatDate(new Date(trade.time * 1000).toISOString(), { 
                              hour: '2-digit', 
                              minute: '2-digit' 
                            })
                          : formatDate(trade.openTime || trade.timestamp || new Date().toISOString(), { 
                              hour: '2-digit', 
                              minute: '2-digit' 
                            })
                        }
                      </div>
                    </td>
                    <td className="py-4 px-6 text-right">
                      <Button
                        variant="danger"
                        size="sm"
                        onClick={() => handleCloseTrade(tradeId)}
                        disabled={isClosing}
                        loading={isClosing}
                      >
                        <X className="w-4 h-4" />
                      </Button>
                    </td>
                  </motion.tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </CardContent>
    </Card>
  )
}

export default ActiveTrades