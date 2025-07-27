import { motion } from 'framer-motion'
import { Signal, Plus, Filter } from 'lucide-react'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import Button from '@/components/ui/Button'
import TradingSignals from '@/components/dashboard/TradingSignals'

const Signals = () => {
  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Trading Signals</h1>
          <p className="text-slate-600">
            Monitor and manage AI-generated trading signals
          </p>
        </div>
        <div className="flex items-center space-x-3">
          <Button variant="secondary">
            <Filter className="w-4 h-4 mr-2" />
            Filter
          </Button>
          <Button variant="primary">
            <Plus className="w-4 h-4 mr-2" />
            New Signal
          </Button>
        </div>
      </div>

      {/* Main Signals Component */}
      <TradingSignals />

      {/* Additional Signal Analytics */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Signal Performance</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-center py-8">
              <p className="text-slate-600">Signal performance analytics coming soon...</p>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Signal History</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-center py-8">
              <p className="text-slate-600">Signal history tracking coming soon...</p>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

export default Signals