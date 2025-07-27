/**
 * Live Trading Dashboard - Real-time MT5 Integration
 * Shows live account data, trades, and allows dynamic account management
 */

import React, { useState, useEffect, useCallback } from 'react'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { StatusIndicator } from '@/components/ui/StatusIndicator'
import { formatCurrency, formatNumber, formatTime, getProfitColor } from '@/lib/utils'
import { useLiveMT5Updates, useLiveTradesData, useLiveTradingStatus } from '@/lib/websocket'
import toast from 'react-hot-toast'

// Type definitions
interface LiveAccountData {
  login: number
  balance: number
  equity: number
  profit: number
  margin_level: number
  connected: boolean
  error?: string
  server?: string
  currency?: string
}

interface LiveTrade {
  ticket: number
  symbol: string
  type: 'BUY' | 'SELL'
  volume: number
  open_price: number
  current_price: number
  stop_loss: number
  take_profit: number
  profit: number
  profit_pips: number
  swap: number
  commission: number
  open_time: string
  comment: string
}

interface TradingStatus {
  account_number: number
  server: string
  active_trades: number
  total_profit: number
  balance: number
  equity: number
  connected: boolean
  system_status: string
  mt5_connection: string
}

export function LiveTradingDashboard() {
  const [accountData, setAccountData] = useState<LiveAccountData | null>(null)
  const [trades, setTrades] = useState<LiveTrade[]>([])
  const [tradingStatus, setTradingStatus] = useState<TradingStatus | null>(null)
  const [connectionStatus, setConnectionStatus] = useState<'connected' | 'disconnected' | 'connecting'>('connecting')
  const [newAccountForm, setNewAccountForm] = useState({
    login: '',
    password: '',
    server: ''
  })
  const [showAddAccount, setShowAddAccount] = useState(false)
  const [lastUpdate, setLastUpdate] = useState<Date | null>(null)

  // WebSocket subscriptions for live data
  useLiveMT5Updates(useCallback((data: LiveAccountData) => {
    setAccountData(data)
    setLastUpdate(new Date())
    setConnectionStatus(data.connected ? 'connected' : 'disconnected')
  }, []))

  useLiveTradesData(useCallback((data: LiveTrade[]) => {
    setTrades(data || [])
    setLastUpdate(new Date())
  }, []))

  useLiveTradingStatus(useCallback((data: TradingStatus) => {
    setTradingStatus(data)
    setConnectionStatus(data.connected ? 'connected' : 'disconnected')
  }, []))

  // Add new MT5 account
  const handleAddAccount = async () => {
    try {
      const response = await fetch('/api/live/accounts/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          login: parseInt(newAccountForm.login),
          password: newAccountForm.password,
          server: newAccountForm.server
        })
      })

      const result = await response.json()

      if (result.success) {
        toast.success(`Account ${newAccountForm.login} added successfully`)
        setNewAccountForm({ login: '', password: '', server: '' })
        setShowAddAccount(false)
      } else {
        toast.error(result.error || 'Failed to add account')
      }
    } catch (error) {
      toast.error('Error adding account')
      console.error('Error adding account:', error)
    }
  }

  // Close trade
  const handleCloseTrade = async (ticket: number) => {
    try {
      const response = await fetch('/api/live/actions/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          action: 'close',
          ticket: ticket
        })
      })

      const result = await response.json()

      if (result.success) {
        toast.success(`Trade #${ticket} closed successfully`)
      } else {
        toast.error(result.error || 'Failed to close trade')
      }
    } catch (error) {
      toast.error('Error closing trade')
      console.error('Error closing trade:', error)
    }
  }

  // Account summary section
  const AccountSummary = () => {
    if (!accountData && !tradingStatus) {
      return (
        <Card className="p-6">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold text-slate-900">Account Summary</h3>
            <StatusIndicator status="connecting" />
          </div>
          <p className="text-slate-600 mt-2">Connecting to MT5...</p>
        </Card>
      )
    }

    const data = accountData || tradingStatus
    if (!data) return null

    return (
      <Card className="p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-slate-900">Account Summary</h3>
          <div className="flex items-center space-x-2">
            <StatusIndicator status={data.connected ? 'online' : 'offline'} />
            <span className="text-sm text-slate-600">
              {data.connected ? 'Connected' : 'Disconnected'}
            </span>
          </div>
        </div>

        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <div>
            <p className="text-sm text-slate-600">Account</p>
            <p className="text-lg font-semibold">{data.login || data.account_number || 'N/A'}</p>
            {tradingStatus?.server && (
              <p className="text-xs text-slate-500">{tradingStatus.server}</p>
            )}
          </div>
          
          <div>
            <p className="text-sm text-slate-600">Balance</p>
            <p className="text-lg font-semibold">{formatCurrency(data.balance || 0)}</p>
          </div>
          
          <div>
            <p className="text-sm text-slate-600">Equity</p>
            <p className="text-lg font-semibold">{formatCurrency(data.equity || 0)}</p>
          </div>
          
          <div>
            <p className="text-sm text-slate-600">Daily P&L</p>
            <p className={`text-lg font-semibold ${getProfitColor(data.profit || 0)}`}>
              {data.profit > 0 ? '+' : ''}{formatCurrency(data.profit || 0)}
            </p>
          </div>
        </div>

        {data.margin_level && (
          <div className="mt-4 pt-4 border-t border-slate-200">
            <div className="flex justify-between items-center">
              <span className="text-sm text-slate-600">Margin Level</span>
              <span className="text-sm font-medium">
                {formatNumber(data.margin_level, 0)}%
              </span>
            </div>
          </div>
        )}

        {lastUpdate && (
          <div className="mt-2 text-xs text-slate-500">
            Last update: {formatTime(lastUpdate)}
          </div>
        )}
      </Card>
    )
  }

  // Active trades section
  const ActiveTrades = () => (
    <Card className="p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-slate-900">
          Active Trades ({trades.length})
        </h3>
        <StatusIndicator status={connectionStatus} />
      </div>

      {trades.length === 0 ? (
        <p className="text-slate-600 text-center py-8">No active trades</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="text-left text-sm text-slate-600 border-b border-slate-200">
                <th className="pb-2">Ticket</th>
                <th className="pb-2">Symbol</th>
                <th className="pb-2">Type</th>
                <th className="pb-2">Volume</th>
                <th className="pb-2">Entry Price</th>
                <th className="pb-2">Current Price</th>
                <th className="pb-2">Profit</th>
                <th className="pb-2">Pips</th>
                <th className="pb-2">Actions</th>
              </tr>
            </thead>
            <tbody>
              {trades.map((trade) => (
                <tr key={trade.ticket} className="border-b border-slate-100">
                  <td className="py-3 text-sm font-mono">{trade.ticket}</td>
                  <td className="py-3 text-sm font-medium">{trade.symbol}</td>
                  <td className="py-3">
                    <span className={`text-xs px-2 py-1 rounded-full ${
                      trade.type === 'BUY' 
                        ? 'bg-green-100 text-green-800' 
                        : 'bg-red-100 text-red-800'
                    }`}>
                      {trade.type}
                    </span>
                  </td>
                  <td className="py-3 text-sm">{trade.volume}</td>
                  <td className="py-3 text-sm font-mono">{trade.open_price.toFixed(5)}</td>
                  <td className="py-3 text-sm font-mono">{trade.current_price.toFixed(5)}</td>
                  <td className={`py-3 text-sm font-medium ${getProfitColor(trade.profit)}`}>
                    {trade.profit > 0 ? '+' : ''}{formatCurrency(trade.profit)}
                  </td>
                  <td className={`py-3 text-sm ${getProfitColor(trade.profit_pips)}`}>
                    {trade.profit_pips > 0 ? '+' : ''}{trade.profit_pips.toFixed(1)}
                  </td>
                  <td className="py-3">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => handleCloseTrade(trade.ticket)}
                      className="text-xs"
                    >
                      Close
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </Card>
  )

  // Add account form
  const AddAccountForm = () => (
    <Card className="p-6">
      <h3 className="text-lg font-semibold text-slate-900 mb-4">Add MT5 Account</h3>
      
      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            Account Login
          </label>
          <input
            type="number"
            value={newAccountForm.login}
            onChange={(e) => setNewAccountForm(prev => ({ ...prev, login: e.target.value }))}
            className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="107033449"
          />
        </div>
        
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            Password
          </label>
          <input
            type="password"
            value={newAccountForm.password}
            onChange={(e) => setNewAccountForm(prev => ({ ...prev, password: e.target.value }))}
            className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="Account password"
          />
        </div>
        
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            Server
          </label>
          <input
            type="text"
            value={newAccountForm.server}
            onChange={(e) => setNewAccountForm(prev => ({ ...prev, server: e.target.value }))}
            className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="Ava-Demo1-MT5"
          />
        </div>
        
        <div className="flex space-x-2">
          <Button onClick={handleAddAccount} className="flex-1">
            Add Account
          </Button>
          <Button 
            variant="outline" 
            onClick={() => setShowAddAccount(false)}
            className="flex-1"
          >
            Cancel
          </Button>
        </div>
      </div>
    </Card>
  )

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Live Trading Dashboard</h1>
          <p className="text-slate-600">Real-time MT5 account monitoring and trade management</p>
        </div>
        
        <div className="flex items-center space-x-2">
          <Button
            variant="outline"
            onClick={() => setShowAddAccount(!showAddAccount)}
          >
            {showAddAccount ? 'Cancel' : 'Add Account'}
          </Button>
          
          <div className="flex items-center space-x-2">
            <StatusIndicator status={connectionStatus} />
            <span className="text-sm text-slate-600 capitalize">{connectionStatus}</span>
          </div>
        </div>
      </div>

      {/* Add account form */}
      {showAddAccount && <AddAccountForm />}

      {/* Account summary */}
      <AccountSummary />

      {/* Active trades */}
      <ActiveTrades />

      {/* System status */}
      {tradingStatus && (
        <Card className="p-6">
          <h3 className="text-lg font-semibold text-slate-900 mb-4">System Status</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <p className="text-sm text-slate-600">Connection Status</p>
              <p className="text-sm font-medium">{tradingStatus.mt5_connection}</p>
            </div>
            
            <div>
              <p className="text-sm text-slate-600">Active Trades</p>
              <p className="text-sm font-medium">{tradingStatus.active_trades}</p>
            </div>
            
            <div>
              <p className="text-sm text-slate-600">Total Profit</p>
              <p className={`text-sm font-medium ${getProfitColor(tradingStatus.total_profit)}`}>
                {tradingStatus.total_profit > 0 ? '+' : ''}{formatCurrency(tradingStatus.total_profit)}
              </p>
            </div>
          </div>
        </Card>
      )}
    </div>
  )
}