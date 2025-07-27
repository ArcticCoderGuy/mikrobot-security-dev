import { cn, getStatusDotColor } from '@/lib/utils'

interface StatusIndicatorProps {
  status: 'online' | 'offline' | 'pending' | 'connecting'
  label: string
  size?: 'sm' | 'md' | 'lg'
  showLabel?: boolean
  className?: string
}

const StatusIndicator = ({
  status,
  label,
  size = 'md',
  showLabel = true,
  className,
}: StatusIndicatorProps) => {
  const sizes = {
    sm: {
      dot: 'w-2 h-2',
      text: 'text-xs',
      gap: 'space-x-1.5',
    },
    md: {
      dot: 'w-2.5 h-2.5',
      text: 'text-sm',
      gap: 'space-x-2',
    },
    lg: {
      dot: 'w-3 h-3',
      text: 'text-base',
      gap: 'space-x-2.5',
    },
  }

  const sizeConfig = sizes[size]

  return (
    <div className={cn('flex items-center', sizeConfig.gap, className)}>
      <div
        className={cn(
          'rounded-full',
          sizeConfig.dot,
          getStatusDotColor(status),
          status === 'pending' && 'animate-pulse'
        )}
      />
      {showLabel && (
        <span className={cn('font-medium text-slate-700', sizeConfig.text)}>
          {label}
        </span>
      )}
    </div>
  )
}

export default StatusIndicator
export { StatusIndicator }