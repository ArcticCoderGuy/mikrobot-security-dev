// Core Trading Types
export interface Trade {
  id?: number
  ticket?: number
  symbol: string
  type: 'BUY' | 'SELL'
  volume: number
  openPrice?: number
  price_open?: number
  currentPrice?: number
  price_current?: number
  profit: number
  status?: 'opened' | 'closed' | 'pending'
  openTime?: string
  time?: number
  closeTime?: string
  stopLoss?: number
  takeProfit?: number
  timestamp?: string
}

export interface Signal {
  id: number | string
  symbol: string
  direction: 'BUY' | 'SELL'
  strength?: number
  signal_strength?: string
  entry?: number
  entry_price?: number
  stopLoss?: number
  stop_loss?: number
  takeProfit?: number
  take_profit?: number
  status: 'pending' | 'approved' | 'rejected' | 'executed'
  timestamp?: string
  received_at?: string
  signal_timestamp?: string
  signalType?: string
  ea_name?: string
  timeframe?: string
  riskReward?: number
  confidence?: number
  mock?: boolean
}

export interface AccountInfo {
  balance: number
  equity: number
  margin: number
  freeMargin: number
  marginLevel: number
  profit: number
  currency: string
  leverage: number
  server: string
  account: number
}

export interface SystemStatus {
  django: boolean
  mt5: boolean
  mcp: boolean
  websocket: boolean
  lastUpdate?: string
}

// Enterprise Strategy Types (from Session #8)
export interface EnterpriseMetrics {
  weeklyTarget: number
  currentProgress: number
  tradingPhase: 'weekly_goal' | 'added_profit'
  pairWeeklyGoals: Record<string, WeeklyGoalStatus>
}

export interface WeeklyGoalStatus {
  pair: string
  targetPercentage: number
  currentProfit: number
  goalAchieved: boolean
  tradesThisWeek: number
  weekStart: string
}

export interface ATRMetrics {
  current: number
  min: number
  max: number
  isValid: boolean
  atrInPips: number
}

export interface FibonacciSettings {
  defaultLevel: string
  availableLevels: string[]
  userPreference?: string
}

// U-Cell Performance Metrics (from Session #8)
export interface UCellMetrics {
  cellId: number
  name: string
  performance: number
  cpkValue: number
  status: 'factory' | 'robust' | 'premium'
  processingTime: number
  errorRate: number
  throughput: number
}

// Real-time Data Types
export interface PriceData {
  symbol: string
  bid: number
  ask: number
  spread: number
  timestamp: string
}

export interface PerformanceMetrics {
  totalTrades: number
  winRate: number
  averageProfit: number
  maxDrawdown: number
  sharpeRatio: number
  profitFactor: number
  dailyPnL: Array<{
    date: string
    pnl: number
    trades: number
  }>
}

// API Response Types
export interface ApiResponse<T> {
  success: boolean
  data: T
  message?: string
  timestamp: string
}

export interface PaginatedResponse<T> {
  results: T[]
  count: number
  next?: string
  previous?: string
}

// WebSocket Message Types
export interface WebSocketMessage {
  type: 'price_update' | 'trade_update' | 'signal_update' | 'system_status' | 'account_update'
  data: any
  timestamp: string
}

// Component Props Types
export interface ComponentProps {
  className?: string
  children?: React.ReactNode
}

// Form Types
export interface LoginForm {
  username: string
  password: string
}

export interface TradeForm {
  symbol: string
  type: 'BUY' | 'SELL'
  volume: number
  stopLoss?: number
  takeProfit?: number
}

export interface SettingsForm {
  riskPercentage: number
  weeklyTarget: number
  fibonacciLevel: string
  tradingPairs: string[]
  notifications: {
    email: boolean
    telegram: boolean
    discord: boolean
  }
}

// Error Types
export interface ApiError {
  message: string
  code?: string
  details?: Record<string, any>
}

// Chart Data Types
export interface ChartDataPoint {
  time: string
  value: number
  volume?: number
}

export interface CandlestickData {
  time: string
  open: number
  high: number
  low: number
  close: number
  volume: number
}