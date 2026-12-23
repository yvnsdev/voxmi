import { cn } from '@/lib/utils'
import { TrendingDown, TrendingUp, Minus, Paperclip } from 'lucide-react'

/**
 * Sección 4 — Medidas con impacto visible.
 * 
 * Muestra el Antes/Después de cada medida verificada,
 * con barras comparativas y evidencia adjunta.
 */
export function MedidasConImpacto({ medidas = [] }) {
  if (medidas.length === 0) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <p className="text-sm text-gray-500 text-center py-8">
          Sin medidas con impacto medido aún.
        </p>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200">
      <div className="px-5 py-4 border-b border-gray-100">
        <h2 className="text-sm font-semibold text-gray-900">Impacto de las medidas</h2>
        <p className="text-xs text-gray-400 mt-0.5">
          Comparación antes y después de implementar cada medida
        </p>
      </div>

      <div className="divide-y divide-gray-100">
        {medidas.map((medida) => (
          <div key={medida.id} className="p-5">
            {/* Cabecera de la medida */}
            <div className="flex items-start justify-between mb-3">
              <div>
                <p className="text-sm font-medium text-gray-900">{medida.descripcion}</p>
                <p className="text-xs text-gray-500 mt-0.5">
                  {medida.dimension_nombre} · {medida.estado}
                </p>
              </div>
              {medida.evidencias?.length > 0 && (
                <div className="flex items-center gap-1 text-xs text-gray-400">
                  <Paperclip size={12} />
                  {medida.evidencias.length} evidencia{medida.evidencias.length > 1 ? 's' : ''}
                </div>
              )}
            </div>

            {/* Barras Antes/Después */}
            {medida.antes && medida.despues && (
              <div className="space-y-3">
                <div className="space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="text-xs text-gray-500">Antes (Cuestionario CEAL-SM)</span>
                    <span className="text-xs text-gray-700">{medida.antes.valor}</span>
                  </div>
                  <div className="h-2.5 bg-gray-200 rounded-full overflow-hidden">
                    <div className="h-full bg-red-400 rounded-full" 
                      style={{ width: `${((medida.antes.valor || 0) / 4) * 100}%` }} />
                  </div>
                </div>

                <div className="space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="text-xs text-gray-500">Ahora (Encuesta de seguimiento)</span>
                    <span className="text-xs text-gray-700">{medida.despues.valor}</span>
                  </div>
                  <div className="h-2.5 bg-gray-200 rounded-full overflow-hidden">
                    <div className={cn(
                      'h-full rounded-full',
                      medida.mejora ? 'bg-green-400' : 'bg-red-400'
                    )} style={{ width: `${((medida.despues.valor || 0) / 4) * 100}%` }} />
                  </div>
                </div>

                {/* Indicador de mejora */}
                <div className="flex items-center gap-2">
                  {medida.mejora ? (
                    <>
                      <TrendingDown size={14} className="text-green-500" />
                      <span className="text-xs text-green-700 font-medium">
                        Mejoró {medida.impacto_porcentaje}% ({medida.impacto} puntos)
                      </span>
                    </>
                  ) : (
                    <>
                      <Minus size={14} className="text-gray-400" />
                      <span className="text-xs text-gray-500">Sin cambio significativo</span>
                    </>
                  )}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}