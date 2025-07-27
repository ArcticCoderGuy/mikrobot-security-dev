import { useState } from 'react'
import { useQuery } from 'react-query'
import { motion } from 'framer-motion'
import { BarChart3, TrendingUp, Calendar } from 'lucide-react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import { formatCurrency, formatDate } from '@/lib/utils'
import { analyticsApi } from '@/lib/api'

const PerformanceChart = () => {
  const [timeframe, setTimeframe] = useState<'1d' | '7d' | '30d'>('7d')
  const [chartType, setChartType] = useState<'line' | 'bar'>('line')

  const { data: performanceData, isLoading } = useQuery(
    ['performance-metrics', timeframe],
    () => analyticsApi.getMetrics(timeframe),
    {
      refetchInterval: 60000, // Refetch every minute
    }
  )

  const { data: dailyPnLData } = useQuery(
    ['daily-pnl', timeframe],
    () => analyticsApi.getDailyPnL(timeframe === '1d' ? 1 : timeframe === '7d' ? 7 : 30)
  )

  // Mock data for development
  const mockData = [
    { date: '2025-01-19', pnl: 245.67, trades: 12, winRate: 75 },
    { date: '2025-01-20', pnl: 189.34, trades: 8, winRate: 62.5 },
    { date: '2025-01-21', pnl: 312.45, trades: 15, winRate: 80 },
    { date: '2025-01-22', pnl: 156.78, trades: 10, winRate: 70 },
    { date: '2025-01-23', pnl: 278.90, trades: 11, winRate: 72.7 },
    { date: '2025-01-24', pnl: 334.56, trades: 14, winRate: 85.7 },
    { date: '2025-01-25', pnl: 412.33, trades: 16, winRate: 81.25 },
  ]

  const chartData = dailyPnLData?.data || mockData

  const timeframeOptions = [
    { value: '1d', label: '1D' },
    { value: '7d', label: '7D' },
    { value: '30d', label: '30D' },
  ]

  const totalPnL = chartData.reduce((sum, item) => sum + item.pnl, 0)
  const totalTrades = chartData.reduce((sum, item) => sum + item.trades, 0)
  const avgWinRate = chartData.reduce((sum, item) => sum + item.winRate, 0) / chartData.length

  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white p-3 border border-slate-200 rounded-lg shadow-lg">
          <p className="text-sm font-medium text-slate-900">
            {formatDate(label, { month: 'short', day: 'numeric' })}
          </p>
          <p className="text-sm text-primary-600">
            P&L: {formatCurrency(payload[0].value)}
          </p>
          {payload[0].payload.trades && (
            <p className="text-sm text-slate-600">
              Trades: {payload[0].payload.trades}
            </p>
          )}
          {payload[0].payload.winRate && (
            <p className="text-sm text-success-600">
              Win Rate: {payload[0].payload.winRate.toFixed(1)}%
            </p>
          )}
        </div>
      )
    }
    return null
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle className="flex items-center">
            <BarChart3 className="w-5 h-5 mr-2 text-primary-600" />
            Performance Chart
          </CardTitle>
          <div className="flex items-center space-x-2">
            {/* Chart Type Toggle */}
            <div className="flex items-center border border-slate-200 rounded-lg p-0.5">
              <button
                onClick={() => setChartType('line')}
                className={`p-1.5 rounded-md text-sm transition-colors ${
                  chartType === 'line'
                    ? 'bg-primary-100 text-primary-700'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                <TrendingUp className="w-4 h-4" />
              </button>
              <button
                onClick={() => setChartType('bar')}
                className={`p-1.5 rounded-md text-sm transition-colors ${
                  chartType === 'bar'
                    ? 'bg-primary-100 text-primary-700'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                <BarChart3 className="w-4 h-4" />
              </button>
            </div>

            {/* Timeframe Selector */}
            <div className="flex items-center border border-slate-200 rounded-lg p-0.5">
              {timeframeOptions.map((option) => (
                <button
                  key={option.value}
                  onClick={() => setTimeframe(option.value as any)}
                  className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
                    timeframe === option.value
                      ? 'bg-primary-100 text-primary-700'
                      : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  {option.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      </CardHeader>
      <CardContent>
        {/* Summary Stats */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-6">
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-center p-4 bg-slate-50 rounded-lg"
          >
            <div className="text-2xl font-bold text-slate-900">
              {formatCurrency(totalPnL)}
            </div>
            <div className="text-sm text-slate-600">Total P&L</div>
          </motion.div>
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="text-center p-4 bg-slate-50 rounded-lg"
          >
            <div className="text-2xl font-bold text-slate-900">{totalTrades}</div>
            <div className="text-sm text-slate-600">Total Trades</div>
          </motion.div>
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="text-center p-4 bg-slate-50 rounded-lg"
          >
            <div className="text-2xl font-bold text-slate-900">
              {avgWinRate.toFixed(1)}%
            </div>
            <div className="text-sm text-slate-600">Avg Win Rate</div>
          </motion.div>
        </div>

        {/* Chart */}
        <div className="h-80">
          {isLoading ? (
            <div className="flex items-center justify-center h-full">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
            </div>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              {chartType === 'line' ? (
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis
                    dataKey="date"
                    tickFormatter={(value) => formatDate(value, { month: 'short', day: 'numeric' })}
                    stroke="#64748b"
                    fontSize={12}
                  />
                  <YAxis
                    tickFormatter={(value) => `$${value}`}
                    stroke="#64748b"
                    fontSize={12}
                  />
                  <Tooltip content={<CustomTooltip />} />
                  <Line
                    type="monotone"
                    dataKey="pnl"
                    stroke="#3b82f6"
                    strokeWidth={3}
                    dot={{ fill: '#3b82f6', strokeWidth: 2, r: 4 }}
                    activeDot={{ r: 6, stroke: '#3b82f6', strokeWidth: 2 }}
                  />
                </LineChart>
              ) : (
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis
                    dataKey="date"
                    tickFormatter={(value) => formatDate(value, { month: 'short', day: 'numeric' })}
                    stroke="#64748b"
                    fontSize={12}
                  />
                  <YAxis
                    tickFormatter={(value) => `$${value}`}
                    stroke="#64748b"
                    fontSize={12}
                  />
                  <Tooltip content={<CustomTooltip />} />
                  <Bar
                    dataKey="pnl"
                    fill="#3b82f6"
                    radius={[4, 4, 0, 0]}
                  />
                </BarChart>
              )}
            </ResponsiveContainer>
          )}
        </div>

        {/* Chart Legend */}
        <div className="flex items-center justify-center mt-4 space-x-6 text-sm">
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 bg-primary-600 rounded-full"></div>
            <span className="text-slate-600">Daily P&L</span>
          </div>
          <div className="flex items-center space-x-2">
            <Calendar className="w-4 h-4 text-slate-400" />
            <span className="text-slate-600">Last {timeframe === '1d' ? '24 hours' : timeframe === '7d' ? '7 days' : '30 days'}</span>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}

export default PerformanceChart