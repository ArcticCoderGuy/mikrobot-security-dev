import { useState } from 'react'
import { motion } from 'framer-motion'
import { Settings as SettingsIcon, Save, User, Shield, Bell, Database } from 'lucide-react'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card'
import Button from '@/components/ui/Button'

const Settings = () => {
  const [activeTab, setActiveTab] = useState('trading')

  const tabs = [
    { id: 'trading', label: 'Trading', icon: SettingsIcon },
    { id: 'risk', label: 'Risk Management', icon: Shield },
    { id: 'notifications', label: 'Notifications', icon: Bell },
    { id: 'account', label: 'Account', icon: User },
  ]

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Settings</h1>
          <p className="text-slate-600">
            Configure your trading preferences and system settings
          </p>
        </div>
        <Button variant="primary">
          <Save className="w-4 h-4 mr-2" />
          Save Changes
        </Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Settings Navigation */}
        <div className="lg:col-span-1">
          <Card>
            <CardContent className="p-0">
              <nav className="space-y-1">
                {tabs.map((tab) => (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`w-full flex items-center px-4 py-3 text-left text-sm font-medium transition-colors ${
                      activeTab === tab.id
                        ? 'bg-primary-50 text-primary-700 border-r-2 border-primary-600'
                        : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'
                    }`}
                  >
                    <tab.icon className="w-4 h-4 mr-3" />
                    {tab.label}
                  </button>
                ))}
              </nav>
            </CardContent>
          </Card>
        </div>

        {/* Settings Content */}
        <div className="lg:col-span-3">
          <motion.div
            key={activeTab}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.3 }}
          >
            {activeTab === 'trading' && <TradingSettings />}
            {activeTab === 'risk' && <RiskSettings />}
            {activeTab === 'notifications' && <NotificationSettings />}
            {activeTab === 'account' && <AccountSettings />}
          </motion.div>
        </div>
      </div>
    </div>
  )
}

const TradingSettings = () => (
  <Card>
    <CardHeader>
      <CardTitle>Trading Configuration</CardTitle>
    </CardHeader>
    <CardContent className="space-y-6">
      <div>
        <label className="block text-sm font-medium text-slate-700 mb-2">
          Enterprise Strategy Phase
        </label>
        <select className="input">
          <option value="weekly_goal">Phase 1: Weekly Goal (1:1 trades)</option>
          <option value="added_profit">Phase 2: Added Profit (1:2 trades)</option>
        </select>
      </div>

      <div>
        <label className="block text-sm font-medium text-slate-700 mb-2">
          Weekly Target (%)
        </label>
        <select className="input">
          <option value="5">5%</option>
          <option value="7.5">7.5%</option>
          <option value="10" selected>10%</option>
          <option value="12.5">12.5%</option>
        </select>
      </div>

      <div>
        <label className="block text-sm font-medium text-slate-700 mb-2">
          Fibonacci SL Level
        </label>
        <select className="input">
          <option value="0.236">23.6% (Aggressive)</option>
          <option value="0.382" selected>38.2% (Default)</option>
          <option value="0.500">50.0% (Conservative)</option>
          <option value="0.618">61.8% (Very Conservative)</option>
        </select>
      </div>

      <div>
        <label className="block text-sm font-medium text-slate-700 mb-2">
          Trading Sessions
        </label>
        <div className="space-y-2">
          <label className="flex items-center">
            <input type="checkbox" className="rounded border-slate-300" defaultChecked />
            <span className="ml-2 text-sm text-slate-700">London Session (08:00-17:00 GMT)</span>
          </label>
          <label className="flex items-center">
            <input type="checkbox" className="rounded border-slate-300" defaultChecked />
            <span className="ml-2 text-sm text-slate-700">New York Session (13:00-22:00 GMT)</span>
          </label>
          <label className="flex items-center">
            <input type="checkbox" className="rounded border-slate-300" />
            <span className="ml-2 text-sm text-slate-700">Tokyo Session (23:00-08:00 GMT)</span>
          </label>
        </div>
      </div>
    </CardContent>
  </Card>
)

const RiskSettings = () => (
  <Card>
    <CardHeader>
      <CardTitle>Risk Management</CardTitle>
    </CardHeader>
    <CardContent className="space-y-6">
      <div>
        <label className="block text-sm font-medium text-slate-700 mb-2">
          Risk Per Trade (%)
        </label>
        <input
          type="range"
          min="0.15"
          max="2.0"
          step="0.05"
          defaultValue="1.0"
          className="w-full"
        />
        <div className="flex justify-between text-xs text-slate-500 mt-1">
          <span>0.15%</span>
          <span>1.0%</span>
          <span>2.0%</span>
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium text-slate-700 mb-2">
          ATR Range (pips)
        </label>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-xs text-slate-600 mb-1">Min ATR</label>
            <input type="number" className="input" defaultValue="4" min="2" max="10" />
          </div>
          <div>
            <label className="block text-xs text-slate-600 mb-1">Max ATR</label>
            <input type="number" className="input" defaultValue="12" min="8" max="20" />
          </div>
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium text-slate-700 mb-2">
          Maximum Daily Trades
        </label>
        <input type="number" className="input" defaultValue="20" min="1" max="100" />
      </div>
    </CardContent>
  </Card>
)

const NotificationSettings = () => (
  <Card>
    <CardHeader>
      <CardTitle>Notification Preferences</CardTitle>
    </CardHeader>
    <CardContent className="space-y-6">
      <div>
        <h4 className="font-medium text-slate-900 mb-3">Trading Notifications</h4>
        <div className="space-y-2">
          <label className="flex items-center">
            <input type="checkbox" className="rounded border-slate-300" defaultChecked />
            <span className="ml-2 text-sm text-slate-700">New signals</span>
          </label>
          <label className="flex items-center">
            <input type="checkbox" className="rounded border-slate-300" defaultChecked />
            <span className="ml-2 text-sm text-slate-700">Trade executions</span>
          </label>
          <label className="flex items-center">
            <input type="checkbox" className="rounded border-slate-300" />
            <span className="ml-2 text-sm text-slate-700">Weekly goal achievements</span>
          </label>
        </div>
      </div>

      <div>
        <h4 className="font-medium text-slate-900 mb-3">System Notifications</h4>
        <div className="space-y-2">
          <label className="flex items-center">
            <input type="checkbox" className="rounded border-slate-300" defaultChecked />
            <span className="ml-2 text-sm text-slate-700">Connection status</span>
          </label>
          <label className="flex items-center">
            <input type="checkbox" className="rounded border-slate-300" />
            <span className="ml-2 text-sm text-slate-700">Performance alerts</span>
          </label>
        </div>
      </div>
    </CardContent>
  </Card>
)

const AccountSettings = () => (
  <Card>
    <CardHeader>
      <CardTitle>Account Information</CardTitle>
    </CardHeader>
    <CardContent className="space-y-6">
      <div>
        <label className="block text-sm font-medium text-slate-700 mb-2">
          MT5 Account
        </label>
        <input type="text" className="input" defaultValue="107033449" disabled />
      </div>

      <div>
        <label className="block text-sm font-medium text-slate-700 mb-2">
          Server
        </label>
        <input type="text" className="input" defaultValue="Ava-Demo1-MT5" disabled />
      </div>

      <div>
        <label className="block text-sm font-medium text-slate-700 mb-2">
          Session Status
        </label>
        <div className="flex items-center space-x-2">
          <div className="w-2 h-2 bg-success-500 rounded-full"></div>
          <span className="text-sm text-success-600">Session #9 - Active</span>
        </div>
      </div>
    </CardContent>
  </Card>
)

export default Settings