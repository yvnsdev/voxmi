import { cn } from '@/lib/utils'

export function KPICard({ label, valor, subtexto, color = 'neutral', onClick, className }) {
  const colores = {
    success: 'text-green-700',
    warning: 'text-amber-600',
    danger: 'text-red-600',
    info: 'text-blue-600',
    neutral: 'text-gray-900',
  }

  return (
    <div
      className={cn(
        'bg-white rounded-xl border border-gray-200 p-4',
        onClick && 'cursor-pointer hover:shadow-md transition-shadow',
        className
      )}
      onClick={onClick}
    >
      <p className="text-xs text-gray-500 mb-1">{label}</p>
      <p className={cn('text-2xl font-semibold', colores[color])}>{valor}</p>
      {subtexto && <p className="text-xs text-gray-400 mt-1">{subtexto}</p>}
    </div>
  )
}