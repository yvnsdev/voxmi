import { useAuthStore } from '@/lib/store'
import { cn } from '@/lib/utils'
import { TrendingUp, Shield, Database } from 'lucide-react'

/* ==========================================================================
   PANEL DE APRENDIZAJE — Rediseño Sprint 15
   Muestra cómo el sistema se calibra con los datos de la organización.
   - Pesos IEP: % datos propios vs referencia nacional
   - p_base: % licencias propias vs proxy sectorial
   ========================================================================== */

export function PanelAprendizaje({ pesoLocales, confiabilidad, personaMeses, tasaCEAL }) {
  const pctLocales = (pesoLocales || 0) * 100
  const pctML = 100 - pctLocales

  return (
    <div className="bg-white rounded-xl border border-gray-200">
      <div className="px-5 py-4 border-b border-gray-100">
        <h2 className="text-sm font-semibold text-gray-900 flex items-center gap-2">
          <Database size={15} className="text-voxmi-600" />
          ¿Cómo aprende el sistema?
        </h2>
        <p className="text-xs text-gray-400 mt-0.5">
          El sistema se calibra con tus datos para reflejar tu realidad organizacional
        </p>
      </div>

      <div className="p-5 space-y-4">
        {/* Pesos del diagnóstico (IEP) */}
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <p className="text-xs font-medium text-gray-700">
              Pesos del diagnóstico
            </p>
            {tasaCEAL !== undefined && (
              <span className="text-xs text-gray-400">
                {tasaCEAL >= 80 ? 'Máxima personalización' :
                 tasaCEAL >= 70 ? 'Alta personalización' :
                 tasaCEAL >= 50 ? 'Personalización parcial' :
                 'Referencia nacional'}
              </span>
            )}
          </div>
          
          <div className="flex h-3 rounded-full overflow-hidden bg-gray-100">
            <div className="bg-voxmi-600 transition-all duration-500"
              style={{ width: `${pctLocales}%` }} />
            <div className="bg-gray-300 transition-all duration-500"
              style={{ width: `${pctML}%` }} />
          </div>
          
          <div className="flex items-center justify-between text-xs text-gray-500">
            <span className="flex items-center gap-1">
              <span className="w-2.5 h-2.5 rounded-sm bg-voxmi-600" />
              {pctLocales > 0 ? `${Math.round(pctLocales)}% Tus datos` : 'Sin datos propios'}
            </span>
            <span className="flex items-center gap-1">
              <span className="w-2.5 h-2.5 rounded-sm bg-gray-300" />
              {Math.round(pctML)}% Referencia nacional
            </span>
          </div>

          <p className="text-[11px] text-gray-400 leading-relaxed">
            {pctLocales >= 100 ? 'El sistema refleja completamente la realidad de tu organización.' :
             pctLocales >= 75 ? 'El sistema incorpora mayormente tus datos, combinados con la referencia nacional.' :
             pctLocales >= 50 ? 'El sistema combina tus datos con la referencia nacional en partes iguales.' :
             pctLocales >= 25 ? 'El sistema usa principalmente la referencia nacional, incorporando parcialmente tus datos.' :
             'Sin datos propios suficientes, el sistema usa la referencia nacional. Aplica CEAL-SM para personalizar.'}
          </p>
        </div>

        {/* Confiabilidad (p_base) */}
        {confiabilidad && (
          <div className="pt-3 border-t border-gray-100 space-y-2">
            <div className="flex items-center justify-between">
              <p className="text-xs font-medium text-gray-700">
                Confiabilidad de la proyección
              </p>
              <span className={cn('text-xs px-2 py-0.5 rounded-full font-medium',
                confiabilidad === 'ALTA' ? 'bg-green-100 text-green-700' :
                confiabilidad === 'MEDIA' ? 'bg-blue-100 text-blue-700' :
                confiabilidad === 'BAJA' ? 'bg-amber-100 text-amber-700' :
                'bg-gray-100 text-gray-600')}>
                {confiabilidad}
              </span>
            </div>
            
            <div className="flex items-center gap-2 text-xs text-gray-400">
              <Shield size={12} className="text-gray-400" />
              <span>
                {personaMeses ? `${personaMeses.toLocaleString()} persona-meses de historia` : 'Sin historial suficiente'}
              </span>
            </div>

            <p className="text-[11px] text-gray-400 leading-relaxed">
              {confiabilidad === 'ALTA' ? 'Con más de 2.000 persona-meses, la proyección es altamente confiable.' :
               confiabilidad === 'MEDIA' ? 'La confiabilidad mejorará a ALTA con 2.000 persona-meses.' :
               confiabilidad === 'BAJA' ? 'La confiabilidad mejorará a MEDIA con 1.000 persona-meses.' :
               'Se requiere más historial de datos para mejorar la confiabilidad.'}
            </p>
          </div>
        )}

        {/* Referencia */}
        <div className="pt-2 border-t border-gray-100">
          <p className="text-[11px] text-gray-400">
            <strong>Referencia nacional:</strong> CEAL-SM 2023, N=768.505 trabajadores chilenos.
            Misma referencia que utiliza SUSESO para sus umbrales normativos.
          </p>
        </div>
      </div>
    </div>
  )
}