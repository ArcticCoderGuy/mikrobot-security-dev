import { BarChart3, TrendingUp, Target, Award } from 'lucide-react'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import PerformanceChart from '@/components/dashboard/PerformanceChart'
import UCellMetrics from '@/components/dashboard/UCellMetrics'

const Analytics = () => {
  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Trading Analytics</h1>
          <p className="text-slate-600">
            Comprehensive performance analysis and insights
          </p>
        </div>
      </div>

      {/* Performance Overview */}
      <PerformanceChart />

      {/* Analytics Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* U-Cell Metrics */}
        <div className="lg:col-span-1">
          <UCellMetrics metrics={[]} />
        </div>

        {/* Additional Analytics */}
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <TrendingUp className="w-5 h-5 mr-2 text-success-600" />
                Trading Statistics
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="text-center p-4 bg-slate-50 rounded-lg">
                  <div className="text-2xl font-bold text-slate-900">87.5%</div>
                  <div className="text-sm text-slate-600">Win Rate</div>
                </div>
                <div className="text-center p-4 bg-slate-50 rounded-lg">
                  <div className="text-2xl font-bold text-slate-900">2.3</div>
                  <div className="text-sm text-slate-600">Profit Factor</div>
                </div>
                <div className="text-center p-4 bg-slate-50 rounded-lg">
                  <div className="text-2xl font-bold text-slate-900">1.85</div>
                  <div className="text-sm text-slate-600">Sharpe Ratio</div>
                </div>
                <div className="text-center p-4 bg-slate-50 rounded-lg">
                  <div className="text-2xl font-bold text-slate-900">4.2%</div>
                  <div className="text-sm text-slate-600">Max Drawdown</div>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <Target className="w-5 h-5 mr-2 text-primary-600" />
                Enterprise Strategy Analytics
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <h4 className="font-medium text-slate-900 mb-3">Phase Performance</h4>
                  <div className="space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="text-sm text-slate-600">Phase 1 (1:1 trades)</span>
                      <span className="font-medium text-slate-900">92.3%</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-sm text-slate-600">Phase 2 (1:2 trades)</span>
                      <span className="font-medium text-slate-900">78.5%</span>
                    </div>
                  </div>
                </div>
                <div>
                  <h4 className="font-medium text-slate-900 mb-3">ATR Efficiency</h4>
                  <div className="space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="text-sm text-slate-600">Avg ATR Range</span>
                      <span className="font-medium text-slate-900">6.8 pips</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-sm text-slate-600">Position Accuracy</span>
                      <span className="font-medium text-slate-900">94.7%</span>
                    </div>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}

export default Analytics