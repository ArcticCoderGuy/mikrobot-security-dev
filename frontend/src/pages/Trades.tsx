import { useState } from 'react'
import { useQuery } from 'react-query'
import { motion } from 'framer-motion'
import { TrendingUp, Filter, Download, Plus } from 'lucide-react'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import Button from '@/components/ui/Button'
import ActiveTrades from '@/components/dashboard/ActiveTrades'
import { tradesApi } from '@/lib/api'

const Trades = () => {
  const [filter, setFilter] = useState<'all' | 'opened' | 'closed'>('all')

  const { data: tradesData, isLoading } = useQuery(
    ['trades', filter],
    () => tradesApi.getAll({ status: filter === 'all' ? undefined : filter }),
    {
      refetchInterval: 10000, // Refetch every 10 seconds
    }
  )

  const trades = tradesData?.results || []

  const filterOptions = [
    { value: 'all', label: 'All Trades' },
    { value: 'opened', label: 'Active' },
    { value: 'closed', label: 'Closed' },
  ]

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Trading History</h1>
          <p className="text-slate-600">
            Monitor and manage your trading positions
          </p>
        </div>
        <div className="flex items-center space-x-3">
          <Button variant="secondary">
            <Download className="w-4 h-4 mr-2" />
            Export
          </Button>
          <Button variant="primary">
            <Plus className="w-4 h-4 mr-2" />
            New Trade
          </Button>
        </div>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="p-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <Filter className="w-5 h-5 text-slate-400" />
              <div className="flex items-center space-x-2">
                {filterOptions.map((option) => (
                  <button
                    key={option.value}
                    onClick={() => setFilter(option.value as any)}
                    className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                      filter === option.value
                        ? 'bg-primary-100 text-primary-700'
                        : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
                    }`}
                  >
                    {option.label}
                  </button>
                ))}
              </div>
            </div>
            <div className="text-sm text-slate-600">
              {trades.length} trades found
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Trades List */}
      {isLoading ? (
        <Card>
          <CardContent className="p-6">
            <div className="animate-pulse space-y-4">
              {Array.from({ length: 5 }).map((_, i) => (
                <div key={i} className="flex items-center space-x-4">
                  <div className="h-4 bg-slate-200 rounded w-20"></div>
                  <div className="h-4 bg-slate-200 rounded w-16"></div>
                  <div className="h-4 bg-slate-200 rounded w-24"></div>
                  <div className="h-4 bg-slate-200 rounded w-20"></div>
                  <div className="h-4 bg-slate-200 rounded w-16"></div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      ) : (
        <ActiveTrades trades={trades} />
      )}
    </div>
  )
}

export default Trades