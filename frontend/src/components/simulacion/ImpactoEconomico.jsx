// frontend/src/components/simulacion/ImpactoEconomico.jsx

import { useState, useEffect } from 'react'
import { TrendingUp, TrendingDown, DollarSign, AlertTriangle } from 'lucide-react'
import { cn } from '@/lib/utils'

/**
 * ImpactoEconomico - Cálculo de ROI y costos asociados
 * 
 * Basado en:
 * - Dotación de la empresa
 * - Salario promedio (desde datos económicos o estimación)
 * - Días perdidos por ausentismo (desde siniestralidad)
 * - Proyección de mejora/deterioro del IEP
 */

export default function ImpactoEconomico({ 
  dotacion, 
  iepBase, 
  iepProyectado, 
  impactoPorcentaje,
  escenario = 'deterioro' // 'deterioro' o 'mejora'
}) {
  const [metricas, setMetricas] = useState({
    costoAusentismo: 0,
    ahorroPotencial: 0,
    roi: 0,
    costoMedidas: 0
  })

  // Parámetros económicos base (desde BD en producción)
  const SALARIO_PROMEDIO = 800000 // CLP mensual
  const DIAS_PERDIDOS_BASE = 12 // días por trabajador/año
  const COSTO_DIA = 80000 // CLP
  const COSTO_MEDIDAS_BASE = 5000000 // CLP por intervención

  useEffect(() => {
    if (!dotacion || !iepBase) return

    // Cálculo del ausentismo proyectado
    // Relación: incremento del 10% en IEP → +15% en ausentismo
    const factorImpacto = Math.abs(impactoPorcentaje) / 10
    const incrementoAusentismo = factorImpacto * 0.15
    
    let costoAnual
    let ahorro
    
    if (escenario === 'deterioro') {
      // Escenario de deterioro: aumentan los costos
      const diasExtra = DIAS_PERDIDOS_BASE * incrementoAusentismo
      costoAnual = diasExtra * dotacion * COSTO_DIA
      setMetricas({
        costoAusentismo: Math.round(costoAnual),
        ahorroPotencial: 0,
        roi: 0,
        costoMedidas: COSTO_MEDIDAS_BASE
      })
    } else {
      // Escenario de mejora: se ahorran costos
      const diasAhorrados = DIAS_PERDIDOS_BASE * factorImpacto * 0.15
      ahorro = diasAhorrados * dotacion * COSTO_DIA
      const roiCalculado = ((ahorro - COSTO_MEDIDAS_BASE) / COSTO_MEDIDAS_BASE) * 100
      
      setMetricas({
        costoAusentismo: 0,
        ahorroPotencial: Math.round(ahorro),
        roi: Math.round(roiCalculado),
        costoMedidas: COSTO_MEDIDAS_BASE
      })
    }
  }, [dotacion, iepBase, iepProyectado, impactoPorcentaje, escenario])

  const formatMoney = (value) => {
    if (value >= 1000000) return `$${(value / 1000000).toFixed(1)}M`
    if (value >= 1000) return `$${(value / 1000).toFixed(0)}K`
    return `$${value}`
  }

  if (!dotacion || !iepBase) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-4">
        <div className="flex items-center gap-2 mb-3">
          <DollarSign size={16} className="text-gray-400" />
          <h3 className="text-sm font-semibold text-gray-900">Impacto económico</h3>
        </div>
        <p className="text-xs text-gray-500 text-center py-4">
          Datos insuficientes para calcular impacto económico
        </p>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
      <div className="px-4 py-3 border-b border-gray-100 bg-gray-50">
        <div className="flex items-center gap-2">
          <DollarSign size={16} className="text-gray-600" />
          <h3 className="text-sm font-semibold text-gray-900">Impacto económico</h3>
        </div>
        <p className="text-xs text-gray-500 mt-0.5">
          Proyección basada en {dotacion} trabajadores
        </p>
      </div>
      
      <div className="p-4 space-y-3">
        {/* Indicador principal */}
        <div className="text-center">
          <div className={cn(
            'inline-flex items-center gap-1 px-3 py-1 rounded-full text-sm font-semibold',
            escenario === 'deterioro' ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'
          )}>
            {escenario === 'deterioro' ? (
              <><TrendingUp size={14} /> +{Math.abs(impactoPorcentaje).toFixed(1)}% riesgo</>
            ) : (
              <><TrendingDown size={14} /> {impactoPorcentaje.toFixed(1)}% mejora</>
            )}
          </div>
        </div>
        
        {escenario === 'deterioro' ? (
          <>
            <div className="bg-red-50 rounded-lg p-3">
              <p className="text-xs text-red-600 mb-1">Costo adicional por ausentismo</p>
              <p className="text-xl font-bold text-red-700">{formatMoney(metricas.costoAusentismo)}</p>
              <p className="text-[10px] text-red-500 mt-1">/ año proyectado</p>
            </div>
            <div className="bg-amber-50 rounded-lg p-3">
              <p className="text-xs text-amber-600 mb-1">Costo estimado de medidas</p>
              <p className="text-lg font-semibold text-amber-700">{formatMoney(metricas.costoMedidas)}</p>
              <p className="text-[10px] text-amber-500 mt-1">Intervención focalizada</p>
            </div>
          </>
        ) : (
          <>
            <div className="bg-green-50 rounded-lg p-3">
              <p className="text-xs text-green-600 mb-1">Ahorro potencial</p>
              <p className="text-xl font-bold text-green-700">{formatMoney(metricas.ahorroPotencial)}</p>
              <p className="text-[10px] text-green-500 mt-1">/ año proyectado</p>
            </div>
            <div className="bg-blue-50 rounded-lg p-3">
              <p className="text-xs text-blue-600 mb-1">ROI estimado</p>
              <p className="text-xl font-bold text-blue-700">{metricas.roi}%</p>
              <p className="text-[10px] text-blue-500 mt-1">Retorno sobre inversión</p>
            </div>
          </>
        )}
        
        <p className="text-[10px] text-gray-400 text-center mt-2">
          Estimación basada en parámetros sectoriales. Datos reales mejoran precisión.
        </p>
      </div>
    </div>
  )
}