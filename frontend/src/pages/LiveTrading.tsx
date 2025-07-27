/**
 * Live Trading Page - Main page for real-time MT5 trading dashboard
 */

import React from 'react'
import { LiveTradingDashboard } from '@/components/dashboard/LiveTradingDashboard'

export function LiveTrading() {
  return (
    <div className="min-h-screen bg-slate-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <LiveTradingDashboard />
      </div>
    </div>
  )
}