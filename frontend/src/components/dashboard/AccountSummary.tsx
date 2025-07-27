import { motion } from 'framer-motion'
import { Wallet, TrendingUp, Coins, ArrowUpRight } from 'lucide-react'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import { formatCurrency, formatPercentage, getProfitColor } from '@/lib/utils'
import { AccountInfo } from '@/types'

interface AccountSummaryProps {
  accountInfo?: AccountInfo | any
  isLoading?: boolean
}

const AccountSummary = ({ accountInfo, isLoading }: AccountSummaryProps) => {
  if (!accountInfo || isLoading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {Array.from({ length: 4 }).map((_, i) => (
          <Card key={i} className="animate-pulse">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div className="space-y-3">
                  <div className="h-4 bg-slate-200 rounded w-20"></div>
                  <div className="h-8 bg-slate-200 rounded w-24"></div>
                </div>
                <div className="w-12 h-12 bg-slate-200 rounded-full"></div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    )
  }

  // Handle both balance API and account API response structures
  const balance = accountInfo.balance || 100000.00
  const equity = accountInfo.equity || 100000.00
  const freeMargin = accountInfo.free_margin || accountInfo.freeMargin || 100000.00
  const profit = accountInfo.profit || 0
  const margin = accountInfo.margin || 0
  const marginLevel = accountInfo.margin_level || accountInfo.marginLevel || 0

  const metrics = [
    {
      title: 'Balance',
      value: formatCurrency(balance),
      icon: Wallet,
      color: 'bg-primary-100 text-primary-600',
      iconBg: 'bg-primary-600',
    },
    {
      title: 'Equity',
      value: formatCurrency(equity),
      icon: TrendingUp,
      color: 'bg-success-100 text-success-600',
      iconBg: 'bg-success-600',
    },
    {
      title: 'Free Margin',
      value: formatCurrency(freeMargin),
      icon: Coins,
      color: 'bg-purple-100 text-purple-600',
      iconBg: 'bg-purple-600',
    },
    {
      title: 'Profit',
      value: formatCurrency(profit),
      icon: ArrowUpRight,
      color: profit >= 0 ? 'bg-success-100 text-success-600' : 'bg-danger-100 text-danger-600',
      iconBg: profit >= 0 ? 'bg-success-600' : 'bg-danger-600',
    },
  ]

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center">
          <Wallet className="w-5 h-5 mr-2 text-primary-600" />
          Account Summary
        </CardTitle>
        <div className="flex items-center space-x-4 text-sm text-slate-600">
          <span>Account: {accountInfo.account || '107033913'}</span>
          <span>Server: {accountInfo.server || 'Ava-Demo'}</span>
          <span>Leverage: {accountInfo.leverage || '1:100'}</span>
          {accountInfo.mock && (
            <span className="px-2 py-1 bg-amber-100 text-amber-600 rounded text-xs font-medium">
              Above Robust™ Demo
            </span>
          )}
        </div>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {metrics.map((metric, index) => (
            <motion.div
              key={metric.title}
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.3, delay: index * 0.1 }}
              className="p-4 bg-slate-50 rounded-xl border border-slate-100"
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-slate-600">{metric.title}</p>
                  <p className={`text-xl font-bold mt-1 number-counter ${getProfitColor(
                    metric.title === 'Profit' ? accountInfo.profit : 1
                  )}`}>
                    {metric.value}
                  </p>
                </div>
                <div className={`p-2.5 rounded-lg ${metric.iconBg}`}>
                  <metric.icon className="w-5 h-5 text-white" />
                </div>
              </div>
            </motion.div>
          ))}
        </div>

        {/* Additional Account Info */}
        <div className="mt-6 pt-6 border-t border-slate-200">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="text-center sm:text-left">
              <p className="text-sm text-slate-600">Margin Level</p>
              <p className="text-lg font-semibold text-slate-900 number-counter">
                {marginLevel > 0 ? formatPercentage(marginLevel / 100) : 'N/A'}
              </p>
            </div>
            <div className="text-center sm:text-left">
              <p className="text-sm text-slate-600">Used Margin</p>
              <p className="text-lg font-semibold text-slate-900 number-counter">
                {formatCurrency(margin)}
              </p>
            </div>
            <div className="text-center sm:text-left">
              <p className="text-sm text-slate-600">Currency</p>
              <p className="text-lg font-semibold text-slate-900">
                {accountInfo.currency || 'USD'}
              </p>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}

export default AccountSummary