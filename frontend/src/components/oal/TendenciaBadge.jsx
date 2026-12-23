// frontend/src/components/oal/TendenciaBadge.jsx

import { cn } from '@/lib/utils'

/**
 * Badge de tendencia para mostrar dirección del IGR
 * 
 * @param {Object} props
 * @param {string} props.direccion - "↑", "↓", "→", "?"
 * @param {string} props.tendencia - "subiendo", "bajando", "estable", "sin_datos"
 */
export function TendenciaBadge({ direccion, tendencia }) {
  const colorClasses = {
    subiendo: 'bg-red-100 text-red-700',
    bajando: 'bg-green-100 text-green-700',
    estable: 'bg-gray-100 text-gray-600',
    sin_datos: 'bg-gray-100 text-gray-400'
  }

  const tooltipText = {
    subiendo: 'Riesgo en aumento',
    bajando: 'Riesgo en disminución',
    estable: 'Riesgo estable',
    sin_datos: 'Datos insuficientes'
  }

  return (
    <span 
      className={cn(
        'inline-flex items-center justify-center w-7 h-7 rounded-full text-sm font-medium',
        colorClasses[tendencia] || 'bg-gray-100 text-gray-400'
      )}
      title={tooltipText[tendencia] || 'Sin datos'}
    >
      {direccion}
    </span>
  )
}