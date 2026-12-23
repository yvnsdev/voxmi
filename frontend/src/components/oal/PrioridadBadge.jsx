// frontend/src/components/oal/PrioridadBadge.jsx

import { cn } from '@/lib/utils'

/**
 * Badge de prioridad para mostrar nivel de urgencia
 * 
 * @param {Object} props
 * @param {string} props.prioridad - "ALTA", "MEDIA", "BAJA"
 * @param {string} props.size - "sm", "md" (default: "md")
 */
export function PrioridadBadge({ prioridad, size = "md" }) {
  const config = {
    ALTA: {
      color: 'bg-red-100 text-red-700 border-red-200',
      icono: '🔴',
      label: 'Prioridad Alta',
      descripcion: 'Requiere acción inmediata'
    },
    MEDIA: {
      color: 'bg-yellow-100 text-yellow-700 border-yellow-200',
      icono: '🟡',
      label: 'Prioridad Media',
      descripcion: 'Requiere atención en el corto plazo'
    },
    BAJA: {
      color: 'bg-green-100 text-green-700 border-green-200',
      icono: '🟢',
      label: 'Prioridad Baja',
      descripcion: 'Monitoreo rutinario'
    }
  }

  const sizeClasses = {
    sm: 'px-1.5 py-0.5 text-[10px]',
    md: 'px-2 py-1 text-xs',
    lg: 'px-3 py-1.5 text-sm'
  }

  const selected = config[prioridad] || config.BAJA

  return (
    <span 
      className={cn(
        'inline-flex items-center gap-1 rounded-full border font-medium',
        selected.color,
        sizeClasses[size]
      )}
      title={selected.descripcion}
    >
      <span>{selected.icono}</span>
      <span>{selected.label}</span>
    </span>
  )
}