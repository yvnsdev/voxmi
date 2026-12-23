import { cn } from '@/lib/utils'
import { AlertCircle, Clock, FileX } from 'lucide-react'
import { EmptyState } from '@/components/shared/EmptyState'

const ICONOS_ALERTA = {
  plazo_vencido:       { icono: Clock,       color: 'text-red-500 bg-red-50' },
  ceal_por_vencer:     { icono: FileX,       color: 'text-amber-500 bg-amber-50' },
  sin_diagnostico:     { icono: FileX,       color: 'text-gray-400 bg-gray-50' },
  proyeccion_deterioro: { icono: AlertCircle, color: 'text-orange-500 bg-orange-50' },
}

export function AlertasPortfolio({ alertas = [] }) {
  return (
    <div className="bg-white rounded-xl border border-gray-200 h-full">
      <div className="px-5 py-4 border-b border-gray-100">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-gray-900">Agenda de hoy</h2>
          {alertas.filter(a => a.urgente).length > 0 && (
            <span className="text-xs bg-red-50 text-red-600 px-2 py-0.5 rounded-full border border-red-200">
              {alertas.filter(a => a.urgente).length} urgentes
            </span>
          )}
        </div>
      </div>

      {alertas.length === 0 ? (
        <EmptyState
          titulo="Sin alertas pendientes"
          descripcion="El portfolio está al día. No hay eventos urgentes para hoy."
        />
      ) : (
        <div className="divide-y divide-gray-100 overflow-auto max-h-96">
          {alertas.slice(0, 10).map((alerta, i) => {
            const config = ICONOS_ALERTA[alerta.tipo] ||
                           { icono: AlertCircle, color: 'text-gray-400 bg-gray-50' }
            const Icono = config.icono

            return (
              <div key={i} className="px-5 py-3.5">
                <div className="flex items-start gap-3">
                  <div className={cn(
                    'w-7 h-7 rounded-lg flex items-center justify-center',
                    config.color
                  )}>
                    <Icono size={14} />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-xs font-medium text-gray-900 truncate">
                      {alerta.organizacion_nombre}
                    </p>
                    <p className="text-xs text-gray-500 mt-0.5 leading-relaxed">
                      {alerta.mensaje}
                    </p>
                    {alerta.accion_sugerida && (
                      <p className="text-xs text-voxmi-600 mt-1">
                        → {alerta.accion_sugerida}
                      </p>
                    )}
                  </div>
                  {alerta.urgente && (
                    <span className="w-1.5 h-1.5 bg-red-500 rounded-full flex-shrink-0 mt-1.5" />
                  )}
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}