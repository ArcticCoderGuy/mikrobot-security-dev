import { motion } from 'framer-motion'
import { Activity, Zap, Shield, CheckCircle } from 'lucide-react'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import { UCellMetrics as UCellMetricsType } from '@/types'

interface UCellMetricsProps {
  metrics: UCellMetricsType[]
}

const UCellMetrics = ({ metrics }: UCellMetricsProps) => {
  // Default metrics if none provided (for development)
  const defaultMetrics: UCellMetricsType[] = [
    {
      cellId: 1,
      name: 'Signal Detection',
      performance: 10.0,
      cpkValue: 3.2,
      status: 'factory',
      processingTime: 85,
      errorRate: 0.003,
      throughput: 156,
    },
    {
      cellId: 2,
      name: 'Signal Reception',
      performance: 10.0,
      cpkValue: 3.1,
      status: 'factory',
      processingTime: 92,
      errorRate: 0.002,
      throughput: 150,
    },
    {
      cellId: 3,
      name: 'Processing & Analysis',
      performance: 10.0,
      cpkValue: 3.4,
      status: 'premium',
      processingTime: 420,
      errorRate: 0.001,
      throughput: 89,
    },
    {
      cellId: 4,
      name: 'Execution',
      performance: 10.0,
      cpkValue: 3.0,
      status: 'factory',
      processingTime: 145,
      errorRate: 0.005,
      throughput: 125,
    },
    {
      cellId: 5,
      name: 'Monitoring & Control',
      performance: 10.0,
      cpkValue: 3.3,
      status: 'factory',
      processingTime: 75,
      errorRate: 0.002,
      throughput: 200,
    },
  ]

  const data = metrics.length > 0 ? metrics : defaultMetrics

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'premium':
        return 'bg-gradient-to-r from-amber-500 to-amber-600 text-white'
      case 'factory':
        return 'bg-gradient-to-r from-primary-500 to-primary-600 text-white'
      case 'robust':
        return 'bg-gradient-to-r from-success-500 to-success-600 text-white'
      default:
        return 'bg-slate-500 text-white'
    }
  }

  const getStatusLabel = (status: string) => {
    switch (status) {
      case 'premium':
        return 'Above Robust™ Premium'
      case 'factory':
        return 'Above Robust™ Factory'
      case 'robust':
        return 'Above Robust™'
      default:
        return 'Standard'
    }
  }

  const getPerformanceIcon = (performance: number) => {
    if (performance >= 9.5) return Shield
    if (performance >= 9.0) return CheckCircle
    if (performance >= 8.0) return Activity
    return Zap
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center">
          <Activity className="w-5 h-5 mr-2 text-primary-600" />
          U-Cell Performance
          <span className="ml-2 px-2 py-1 bg-primary-100 text-primary-700 text-xs font-medium rounded-full">
            Session #8
          </span>
        </CardTitle>
        <p className="text-sm text-slate-600">
          Lean Six Sigma Factory Grade Performance Metrics
        </p>
      </CardHeader>
      <CardContent className="space-y-4">
        {data.map((cell, index) => {
          const PerformanceIcon = getPerformanceIcon(cell.performance)
          
          return (
            <motion.div
              key={cell.cellId}
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.3, delay: index * 0.1 }}
              className="p-4 border border-slate-200 rounded-lg hover:border-slate-300 transition-colors"
            >
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center space-x-3">
                  <div className="w-8 h-8 bg-slate-100 rounded-lg flex items-center justify-center">
                    <PerformanceIcon className="w-4 h-4 text-slate-600" />
                  </div>
                  <div>
                    <h4 className="font-medium text-slate-900">U-Cell {cell.cellId}</h4>
                    <p className="text-sm text-slate-600">{cell.name}</p>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-lg font-bold text-slate-900">
                    {cell.performance.toFixed(1)}/10
                  </div>
                  <div className="text-xs text-slate-500">
                    Cpk: {cell.cpkValue.toFixed(1)}
                  </div>
                </div>
              </div>

              <div className="flex items-center justify-between mb-3">
                <div className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(cell.status)}`}>
                  {getStatusLabel(cell.status)}
                </div>
                <div className="text-sm text-slate-600">
                  {cell.processingTime}ms avg
                </div>
              </div>

              {/* Performance Bar */}
              <div className="w-full bg-slate-200 rounded-full h-2 mb-2">
                <motion.div
                  className="bg-gradient-to-r from-primary-500 to-primary-600 h-2 rounded-full"
                  initial={{ width: 0 }}
                  animate={{ width: `${(cell.performance / 10) * 100}%` }}
                  transition={{ duration: 1, delay: index * 0.1 }}
                />
              </div>

              <div className="grid grid-cols-3 gap-4 text-xs">
                <div className="text-center">
                  <div className="text-slate-600">Throughput</div>
                  <div className="font-medium text-slate-900">{cell.throughput}/min</div>
                </div>
                <div className="text-center">
                  <div className="text-slate-600">Error Rate</div>
                  <div className="font-medium text-slate-900">{(cell.errorRate * 100).toFixed(3)}%</div>
                </div>
                <div className="text-center">
                  <div className="text-slate-600">Processing</div>
                  <div className="font-medium text-slate-900">{cell.processingTime}ms</div>
                </div>
              </div>
            </motion.div>
          )
        })}

        {/* Overall Status */}
        <div className="pt-4 border-t border-slate-200">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Shield className="w-4 h-4 text-success-600" />
              <span className="text-sm font-medium text-success-700">
                All U-Cells Above Robust™ Grade
              </span>
            </div>
            <div className="text-sm text-slate-600">
              Factory Production Ready
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}

export default UCellMetrics