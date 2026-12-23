import { cn } from '@/lib/utils'
import { ESTADOS_RIESGO, ESTADOS_MEDIDA, ESTADOS_CUMPLIMIENTO } from '@/constants/lenguaje'

export function EstadoRiesgoBadge({ estadoCodigo, size = 'sm' }) {
  const estado = ESTADOS_RIESGO[estadoCodigo] || ESTADOS_RIESGO.ESTADO_NO_CLASIFICADO
  return (
    <span className={cn(
      'inline-flex items-center gap-1 px-2 py-0.5 rounded-full border font-medium',
      size === 'sm' ? 'text-xs' : 'text-sm',
      estado.colorClass
    )}>
      <span>{estado.icono}</span>
      <span>{estado.etiqueta}</span>
    </span>
  )
}

export function EstadoMedidaBadge({ estadoCodigo }) {
  const estado = ESTADOS_MEDIDA[estadoCodigo] || { etiqueta: estadoCodigo, colorClass: 'text-gray-600 bg-gray-50' }
  return (
    <span className={cn(
      'inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium',
      estado.colorClass
    )}>
      {estado.etiqueta}
    </span>
  )
}

export function EstadoCumplimientoBadge({ estadoCodigo, size = 'sm' }) {
  const estado = ESTADOS_CUMPLIMIENTO[estadoCodigo] || ESTADOS_CUMPLIMIENTO.PARCIAL
  return (
    <span className={cn(
      'inline-flex items-center px-3 py-1 rounded-lg border font-semibold',
      size === 'lg' ? 'text-base' : 'text-sm',
      estado.bgClass, estado.colorClass
    )}>
      {estado.etiqueta}
    </span>
  )
}