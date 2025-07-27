import { type ClassValue, clsx } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatCurrency(
  amount: number,
  currency = 'USD',
  minimumFractionDigits = 2
): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency,
    minimumFractionDigits,
    maximumFractionDigits: minimumFractionDigits,
  }).format(amount)
}

export function formatNumber(
  number: number,
  minimumFractionDigits = 0,
  maximumFractionDigits = 2
): string {
  return new Intl.NumberFormat('en-US', {
    minimumFractionDigits,
    maximumFractionDigits,
  }).format(number)
}

export function formatPercentage(
  number: number,
  minimumFractionDigits = 1
): string {
  return new Intl.NumberFormat('en-US', {
    style: 'percent',
    minimumFractionDigits,
    maximumFractionDigits: 2,
  }).format(number / 100)
}

export function formatDate(
  date: string | Date,
  options?: Intl.DateTimeFormatOptions
): string {
  const defaultOptions: Intl.DateTimeFormatOptions = {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  }
  
  return new Intl.DateTimeFormat('en-US', { ...defaultOptions, ...options }).format(
    typeof date === 'string' ? new Date(date) : date
  )
}

export function formatTime(date: string | Date): string {
  return new Intl.DateTimeFormat('en-US', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
  }).format(typeof date === 'string' ? new Date(date) : date)
}

export function getProfitColor(profit: number): string {
  if (profit > 0) return 'text-success-600'
  if (profit < 0) return 'text-danger-600'
  return 'text-slate-600'
}

export function getStatusColor(status: string): string {
  switch (status.toLowerCase()) {
    case 'online':
    case 'connected':
    case 'active':
    case 'approved':
    case 'executed':
      return 'text-success-600'
    case 'offline':
    case 'disconnected':
    case 'inactive':
    case 'rejected':
    case 'failed':
      return 'text-danger-600'
    case 'pending':
    case 'processing':
    case 'waiting':
      return 'text-amber-600'
    default:
      return 'text-slate-600'
  }
}

export function getStatusDotColor(status: string): string {
  switch (status.toLowerCase()) {
    case 'online':
    case 'connected':
    case 'active':
    case 'approved':
    case 'executed':
      return 'bg-success-500'
    case 'offline':
    case 'disconnected':
    case 'inactive':
    case 'rejected':
    case 'failed':
      return 'bg-danger-500'
    case 'pending':
    case 'processing':
    case 'waiting':
      return 'bg-amber-500'
    default:
      return 'bg-slate-400'
  }
}

export function calculatePips(openPrice: number, currentPrice: number, symbol: string): number {
  const isJPY = symbol.includes('JPY')
  const pipMultiplier = isJPY ? 100 : 10000
  return Math.abs((currentPrice - openPrice) * pipMultiplier)
}

export function formatPips(pips: number): string {
  return `${pips.toFixed(1)} pips`
}

export function debounce<T extends (...args: any[]) => void>(
  func: T,
  wait: number
): (...args: Parameters<T>) => void {
  let timeout: NodeJS.Timeout
  return (...args: Parameters<T>) => {
    clearTimeout(timeout)
    timeout = setTimeout(() => func(...args), wait)
  }
}

export function throttle<T extends (...args: any[]) => void>(
  func: T,
  limit: number
): (...args: Parameters<T>) => void {
  let inThrottle: boolean
  return (...args: Parameters<T>) => {
    if (!inThrottle) {
      func(...args)
      inThrottle = true
      setTimeout(() => (inThrottle = false), limit)
    }
  }
}

export function generateId(): string {
  return Math.random().toString(36).substr(2, 9)
}

export function sleep(ms: number): Promise<void> {
  return new Promise(resolve => setTimeout(resolve, ms))
}