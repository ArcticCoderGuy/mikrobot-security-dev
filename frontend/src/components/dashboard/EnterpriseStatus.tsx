import { motion } from 'framer-motion'
import { Trophy, Target, TrendingUp, Calendar, Clock, ArrowRight } from 'lucide-react'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import { formatPercentage, formatCurrency } from '@/lib/utils'
import { EnterpriseMetrics } from '@/types'

interface EnterpriseStatusProps {
  metrics?: EnterpriseMetrics
}

const EnterpriseStatus = ({ metrics }: EnterpriseStatusProps) => {
  // Mock data if no metrics provided (for development)
  const defaultMetrics: EnterpriseMetrics = {
    weeklyTarget: 10.0,
    currentProgress: 7.2,
    tradingPhase: 'weekly_goal',
    pairWeeklyGoals: {
      EURUSD: {
        pair: 'EURUSD',
        targetPercentage: 10.0,
        currentProfit: 8.5,
        goalAchieved: false,
        tradesThisWeek: 12,
        weekStart: new Date().toISOString(),
      },
      GBPUSD: {
        pair: 'GBPUSD',
        targetPercentage: 10.0,
        currentProfit: 12.3,
        goalAchieved: true,
        tradesThisWeek: 8,
        weekStart: new Date().toISOString(),
      },
    },
  }

  const data = metrics || defaultMetrics
  const progressPercentage = (data.currentProgress / data.weeklyTarget) * 100

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center">
          <Trophy className="w-5 h-5 mr-2 text-amber-600" />
          Captain Picard's Enterprise Strategy
          <span className="ml-2 px-2 py-1 bg-primary-100 text-primary-700 text-xs font-medium rounded-full">
            Session #8 Integration
          </span>
        </CardTitle>
        <p className="text-sm text-slate-600">
          Advanced Two-Phase Take-Profit Strategy with ATR Position Sizing
        </p>
      </CardHeader>
      <CardContent>
        {/* Current Phase Status */}
        <div className="mb-6">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center space-x-3">
              <div className="flex items-center px-3 py-1.5 bg-primary-50 text-primary-700 rounded-lg text-sm font-medium">
                <Target className="w-4 h-4 mr-1.5" />
                Phase {data.tradingPhase === 'weekly_goal' ? '1' : '2'}
              </div>
              <span className="text-sm text-slate-600">
                {data.tradingPhase === 'weekly_goal' ? 'Weekly Goal (1:1 trades)' : 'Added Profit (1:2 trades)'}
              </span>
            </div>
            <div className="text-right">
              <p className="text-sm text-slate-600">Weekly Progress</p>
              <p className="text-lg font-bold text-slate-900">
                {formatPercentage(data.currentProgress)} / {formatPercentage(data.weeklyTarget)}
              </p>
            </div>
          </div>

          {/* Progress Bar */}
          <div className="w-full bg-slate-200 rounded-full h-3">
            <motion.div
              className="bg-gradient-to-r from-primary-500 to-primary-600 h-3 rounded-full"
              initial={{ width: 0 }}
              animate={{ width: `${Math.min(progressPercentage, 100)}%` }}
              transition={{ duration: 1, ease: 'easeOut' }}
            />
          </div>
          <div className="flex justify-between text-xs text-slate-500 mt-1">
            <span>0%</span>
            <span>{progressPercentage.toFixed(1)}%</span>
            <span>100%</span>
          </div>
        </div>

        {/* Pair Performance Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
          {Object.entries(data.pairWeeklyGoals).map(([symbol, goal]) => (
            <motion.div
              key={symbol}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className={`p-4 rounded-xl border-2 transition-all ${
                goal.goalAchieved 
                  ? 'bg-success-50 border-success-200' 
                  : 'bg-slate-50 border-slate-200'
              }`}
            >
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center space-x-2">
                  <span className="font-bold text-slate-900">{symbol}</span>
                  {goal.goalAchieved && (
                    <div className="w-2 h-2 bg-success-500 rounded-full animate-pulse" />
                  )}
                </div>
                <span className="text-sm text-slate-600">{goal.tradesThisWeek} trades</span>
              </div>
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-slate-600">Progress</p>
                  <p className={`font-semibold ${
                    goal.goalAchieved ? 'text-success-600' : 'text-slate-900'
                  }`}>
                    {formatPercentage(goal.currentProfit)}
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-xs text-slate-500">Target</p>
                  <p className="text-sm font-medium text-slate-700">
                    {formatPercentage(goal.targetPercentage)}
                  </p>
                </div>
              </div>
              
              {/* Mini progress bar */}
              <div className="w-full bg-slate-200 rounded-full h-1.5 mt-2">
                <motion.div
                  className={`h-1.5 rounded-full ${
                    goal.goalAchieved ? 'bg-success-500' : 'bg-primary-500'
                  }`}
                  initial={{ width: 0 }}
                  animate={{ width: `${Math.min((goal.currentProfit / goal.targetPercentage) * 100, 100)}%` }}
                  transition={{ duration: 0.8, delay: 0.2 }}
                />
              </div>
            </motion.div>
          ))}
        </div>

        {/* Enterprise Features */}
        <div className="border-t border-slate-200 pt-4">
          <h4 className="font-medium text-slate-900 mb-3">Enterprise Features Active</h4>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div className="flex items-center space-x-2 text-sm">
              <div className="w-2 h-2 bg-success-500 rounded-full" />
              <span className="text-slate-700">ATR-Based Position Sizing (4-12 pip range)</span>
            </div>
            <div className="flex items-center space-x-2 text-sm">
              <div className="w-2 h-2 bg-success-500 rounded-full" />
              <span className="text-slate-700">Dynamic Break-Even Management</span>
            </div>
            <div className="flex items-center space-x-2 text-sm">
              <div className="w-2 h-2 bg-success-500 rounded-full" />
              <span className="text-slate-700">8 Forex Major Pairs Support</span>
            </div>
            <div className="flex items-center space-x-2 text-sm">
              <div className="w-2 h-2 bg-success-500 rounded-full" />
              <span className="text-slate-700">Session-Aware Trading (London/NY/Tokyo)</span>
            </div>
            <div className="flex items-center space-x-2 text-sm">
              <div className="w-2 h-2 bg-success-500 rounded-full" />
              <span className="text-slate-700">Fibonacci SL/TP (0.382 default)</span>
            </div>
            <div className="flex items-center space-x-2 text-sm">
              <div className="w-2 h-2 bg-success-500 rounded-full" />
              <span className="text-slate-700">User Risk Controls (0.15%-2.0%)</span>
            </div>
          </div>
        </div>

        {/* Phase Transition Indicator */}
        {data.tradingPhase === 'weekly_goal' && progressPercentage >= 90 && (
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="mt-4 p-3 bg-amber-50 border border-amber-200 rounded-lg"
          >
            <div className="flex items-center space-x-2">
              <Clock className="w-4 h-4 text-amber-600" />
              <span className="text-sm font-medium text-amber-800">
                Approaching Phase 2 transition (Added Profit mode)
              </span>
              <ArrowRight className="w-4 h-4 text-amber-600" />
            </div>
          </motion.div>
        )}
      </CardContent>
    </Card>
  )
}

export default EnterpriseStatus