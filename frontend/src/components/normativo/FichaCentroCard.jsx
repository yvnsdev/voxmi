import { cn } from '@/lib/utils'
import { TrendingUp, TrendingDown, Minus, AlertTriangle, Users } from 'lucide-react'

/* ==========================================================================
   FichaCentroCard — Card resumen por centro de costo
   Muestra: nombre, dotación, exposición, presión, estado y dimensiones críticas
   ========================================================================== */

function colorEstado(estado) {
  if (!estado) return 'border-gray-200 bg-gray-50'
  if (estado.includes('R4')) return 'border-red-300 bg-red-50'
  if (estado.includes('R3')) return 'border-orange-300 bg-orange-50'
  if (estado.includes('R2')) return 'border-amber-200 bg-amber-50'
  if (estado.includes('R5') || estado.includes('R1')) return 'border-green-300 bg-green-50'
  return 'border-gray-200 bg-gray-50'
}

function estadoSimple(estado) {
  if (!estado) return 'Sin datos'
  if (estado.includes('R4')) return 'Riesgo crítico'
  if (estado.includes('R3')) return 'Riesgo activo'
  if (estado.includes('R2')) return 'Atención'
  if (estado.includes('R5')) return 'En recuperación'
  if (estado.includes('R1')) return 'Equilibrio'
  return estado
}

function colorExposicion(valor) {
  if (valor >= 75) return 'text-red-600'
  if (valor >= 50) return 'text-amber-600'
  return 'text-green-600'
}

function iconoTendencia(tendencia) {
  if (tendencia === 'ASCENDENTE') return <TrendingUp size={14} className="text-red-500" />
  if (tendencia === 'DESCENDENTE') return <TrendingDown size={14} className="text-green-500" />
  return <Minus size={14} className="text-gray-400" />
}

export function FichaCentroCard({ centro, onClick, seleccionado }) {
  if (!centro) return null

  const exposicion = centro.exposicion || 50
  const presion = centro.presion || 35

  return (
    <button
      onClick={() => onClick?.(centro)}
      className={cn(
        'w-full text-left p-4 rounded-xl border-2 transition-all duration-200',
        colorEstado(centro.estado_codigo),
        seleccionado ? 'ring-2 ring-voxmi-500 shadow-md' : 'hover:shadow-sm'
      )}
    >
      {/* Cabecera */}
      <div className="flex items-center justify-between mb-3">
        <div>
          <p className="text-sm font-semibold text-gray-900">{centro.nombre}</p>
          <p className="text-xs text-gray-500 flex items-center gap-1">
            <Users size={10} />
            {centro.dotacion} trabajadores
          </p>
        </div>
        <span className={cn(
          'text-xs px-2 py-0.5 rounded-full border font-medium',
          centro.estado_codigo?.includes('R4') ? 'text-red-700 bg-red-100 border-red-200' :
          centro.estado_codigo?.includes('R3') ? 'text-orange-700 bg-orange-100 border-orange-200' :
          centro.estado_codigo?.includes('R2') ? 'text-amber-700 bg-amber-100 border-amber-200' :
          'text-green-700 bg-green-100 border-green-200'
        )}>
          {estadoSimple(centro.estado_codigo)}
        </span>
      </div>

      {/* Métricas */}
      <div className="grid grid-cols-3 gap-3 mb-3">
        <div className="text-center">
          <p className="text-[10px] text-gray-400 uppercase">Exposición</p>
          <p className={cn('text-lg font-bold', colorExposicion(exposicion))}>
            {Math.round(exposicion)}%
          </p>
        </div>
        <div className="text-center">
          <p className="text-[10px] text-gray-400 uppercase">Presión</p>
          <p className={cn('text-lg font-bold', presion >= 50 ? 'text-red-600' : 'text-gray-700')}>
            {Math.round(presion)}%
          </p>
        </div>
        <div className="text-center">
          <p className="text-[10px] text-gray-400 uppercase">Tendencia</p>
          <div className="flex justify-center mt-1">{iconoTendencia(centro.tendencia)}</div>
        </div>
      </div>

      {/* Alertas */}
      {centro.requiere_accion && (
        <div className="flex items-center gap-1.5 p-2 bg-red-50 rounded-lg">
          <AlertTriangle size={12} className="text-red-500 flex-shrink-0" />
          <p className="text-[11px] text-red-700">{centro.accion || 'Requiere atención'}</p>
        </div>
      )}
    </button>
  )
}