import toast from 'react-hot-toast'
import { WebSocketMessage } from '@/types'

class WebSocketManager {
  private socket: WebSocket | null = null
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 1000
  private listeners: Map<string, Set<(data: any) => void>> = new Map()
  private url: string = ''

  connect(url: string = '/ws/dashboard/') {
    if (this.socket?.readyState === WebSocket.OPEN) {
      return this.socket
    }

    // Convert relative URL to absolute WebSocket URL
    const wsUrl = url.startsWith('ws://') || url.startsWith('wss://') 
      ? url 
      : `ws://localhost:8000${url}`
    
    this.url = wsUrl
    this.socket = new WebSocket(wsUrl)

    this.setupEventHandlers()
    return this.socket
  }

  private setupEventHandlers() {
    if (!this.socket) return

    this.socket.onopen = () => {
      console.log('WebSocket connected')
      this.reconnectAttempts = 0
      toast.success('Real-time connection established')
    }

    this.socket.onclose = (event) => {
      console.log('WebSocket disconnected:', event.reason)
      toast.error('Real-time connection lost')
      this.handleReconnect()
    }

    this.socket.onerror = (error) => {
      console.error('WebSocket connection error:', error)
      this.handleReconnect()
    }

    // Handle incoming messages
    this.socket.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data)
        const { type, data } = message

        // Emit to appropriate listeners
        this.emit(type, data)

        // Handle specific message types with notifications
        switch (type) {
          case 'trade_update':
            if (data.type === 'opened') {
              toast.success(`Trade opened: ${data.symbol} ${data.direction}`)
            } else if (data.type === 'closed') {
              const profit = data.profit || 0
              if (profit > 0) {
                toast.success(`Trade closed with profit: ${data.symbol} +$${profit.toFixed(2)}`)
              } else {
                toast.error(`Trade closed with loss: ${data.symbol} -$${Math.abs(profit).toFixed(2)}`)
              }
            }
            break

          case 'signal_update':
            if (data.status === 'pending') {
              toast(`New signal: ${data.symbol} ${data.direction}`, {
                icon: '📊',
              })
            } else if (data.status === 'executed') {
              toast.success(`Signal executed: ${data.symbol}`)
            }
            break

          case 'enterprise_update':
            if (data.type === 'phase_transition') {
              toast.success(`Phase transition: ${data.fromPhase} → ${data.toPhase}`, {
                duration: 6000,
              })
            } else if (data.type === 'weekly_goal_achieved') {
              toast.success(`🎯 Weekly goal achieved for ${data.pair}!`, {
                duration: 8000,
              })
            }
            break

          case 'ucell_update':
            if (data.type === 'performance_change' && data.newScore > data.oldScore) {
              toast.success(`U-Cell ${data.cellId} performance improved: ${data.newScore}/10`)
            }
            break
        }
      } catch (error) {
        console.error('Error parsing WebSocket message:', error)
      }
    }
  }

  private handleReconnect() {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      toast.error('Failed to reconnect. Please refresh the page.')
      return
    }

    this.reconnectAttempts++
    const delay = this.reconnectDelay * Math.pow(2, this.reconnectAttempts - 1)

    setTimeout(() => {
      console.log(`Attempting to reconnect... (${this.reconnectAttempts}/${this.maxReconnectAttempts})`)
      this.connect(this.url)
    }, delay)
  }

  subscribe(event: string, callback: (data: any) => void) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, new Set())
    }
    this.listeners.get(event)?.add(callback)

    // Return unsubscribe function
    return () => {
      this.listeners.get(event)?.delete(callback)
    }
  }

  private emit(event: string, data: any) {
    const eventListeners = this.listeners.get(event)
    if (eventListeners) {
      eventListeners.forEach(callback => {
        try {
          callback(data)
        } catch (error) {
          console.error(`Error in WebSocket event handler for ${event}:`, error)
        }
      })
    }
  }

  send(event: string, data: any) {
    if (this.socket?.readyState === WebSocket.OPEN) {
      const message = JSON.stringify({ type: event, data })
      this.socket.send(message)
    } else {
      console.warn('WebSocket not connected, cannot send message')
    }
  }

  disconnect() {
    if (this.socket) {
      this.socket.close()
      this.socket = null
    }
    this.listeners.clear()
    this.reconnectAttempts = 0
  }

  isConnected(): boolean {
    return this.socket?.readyState === WebSocket.OPEN || false
  }

  getConnectionId(): string | undefined {
    return this.socket ? 'native-websocket' : undefined
  }
}

// Export singleton instance
export const websocketManager = new WebSocketManager()

// React hook for WebSocket integration
import { useEffect, useRef } from 'react'

export function useWebSocket(url?: string) {
  const wsRef = useRef<WebSocketManager>(websocketManager)

  useEffect(() => {
    const ws = wsRef.current
    ws.connect(url)

    return () => {
      // Don't disconnect on unmount to keep connection alive
      // ws.disconnect()
    }
  }, [url])

  return {
    subscribe: wsRef.current.subscribe.bind(wsRef.current),
    send: wsRef.current.send.bind(wsRef.current),
    isConnected: wsRef.current.isConnected.bind(wsRef.current),
    disconnect: wsRef.current.disconnect.bind(wsRef.current),
  }
}

// Specific hooks for different data types
export function usePriceUpdates(callback: (data: any) => void) {
  const { subscribe } = useWebSocket()
  
  useEffect(() => {
    const unsubscribe = subscribe('price_update', callback)
    return unsubscribe
  }, [subscribe, callback])
}

export function useTradeUpdates(callback: (data: any) => void) {
  const { subscribe } = useWebSocket()
  
  useEffect(() => {
    const unsubscribe = subscribe('trade_update', callback)
    return unsubscribe
  }, [subscribe, callback])
}

export function useSignalUpdates(callback: (data: any) => void) {
  const { subscribe } = useWebSocket()
  
  useEffect(() => {
    const unsubscribe = subscribe('signal_update', callback)
    return unsubscribe
  }, [subscribe, callback])
}

export function useAccountUpdates(callback: (data: any) => void) {
  const { subscribe } = useWebSocket()
  
  useEffect(() => {
    const unsubscribe = subscribe('account_update', callback)
    return unsubscribe
  }, [subscribe, callback])
}

// Live MT5 trading hooks
export function useLiveMT5Updates(callback: (data: any) => void) {
  const { subscribe } = useWebSocket('/ws/dashboard/')
  
  useEffect(() => {
    const unsubscribe = subscribe('account_update', callback)
    return unsubscribe
  }, [subscribe, callback])
}

export function useLiveTradesData(callback: (data: any) => void) {
  const { subscribe } = useWebSocket('/ws/trading/')
  
  useEffect(() => {
    const unsubscribeTrades = subscribe('trades_update', callback)
    return unsubscribeTrades
  }, [subscribe, callback])
}

export function useLiveTradingStatus(callback: (data: any) => void) {
  const { subscribe } = useWebSocket('/ws/trading/')
  
  useEffect(() => {
    const unsubscribeStatus = subscribe('trading_status', callback)
    return unsubscribeStatus
  }, [subscribe, callback])
}

export function useEnterpriseUpdates(callback: (data: any) => void) {
  const { subscribe } = useWebSocket()
  
  useEffect(() => {
    const unsubscribe = subscribe('enterprise_update', callback)
    return unsubscribe
  }, [subscribe, callback])
}

export function useSystemStatus(callback: (data: any) => void) {
  const { subscribe } = useWebSocket()
  
  useEffect(() => {
    const unsubscribe = subscribe('system_status', callback)
    return unsubscribe
  }, [subscribe, callback])
}