// frontend/src/components/simulacion/AlertasPanel.jsx

import { useState, useEffect } from 'react'
import { AlertTriangle, CheckCircle, AlertCircle, Info } from 'lucide-react'
import { cn } from '@/lib/utils'

/**
 * AlertasPanel - Señales tempranas F1-F6
 * 
 * Basado en dimensiones CEAL-SM reales de la organización
 * Las señales se activan cuando la dimensión supera umbrales críticos
 * 
 * F1: Carga de trabajo (CT)
 * F2: Calidad de liderazgo (QL) - inversa
 * F3: Conflicto de rol (CR)
 * F4: Reconocimiento (RC) - inversa
 * F5: Vulnerabilidad (VU)
 * F6: Violencia y acoso (VA)
 */

const SEÑALES = [
  { id: 'F1', nombre: 'Carga de trabajo', dimension: 'CT', tipo: 'directo', umbral: 3.0, critico: 3.5 },
  { id: 'F2', nombre: 'Liderazgo', dimension: 'QL', tipo: 'inverso', umbral: 2.0, critico: 1.5 },
  { id: 'F3', nombre: 'Conflicto de rol', dimension: 'CR', tipo: 'directo', umbral: 2.5, critico: 3.0 },
  { id: 'F4', nombre: 'Reconocimiento', dimension: 'RC', tipo: 'inverso', umbral: 2.0, critico: 1.5 },
  { id: 'F5', nombre: 'Vulnerabilidad', dimension: 'VU', tipo: 'directo', umbral: 2.8, critico: 3.2 },
  { id: 'F6', nombre: 'Violencia y acoso', dimension: 'VA', tipo: 'directo', umbral: 2.0, critico: 2.5 }
]

export default function AlertasPanel({ dimensiones, centroId, centroNombre }) {
  const [alertas, setAlertas] = useState([])
  const [resumen, setResumen] = useState({ criticas: 0, alertas: 0, normales: 0 })

  useEffect(() => {
    if (!dimensiones) return

    const nuevasAlertas = SEÑALES.map(señal => {
      const valor = dimensiones[señal.dimension] || 2.5
      let estado = 'normal'
      
      if (señal.tipo === 'directo') {
        if (valor >= señal.critico) estado = 'critico'
        else if (valor >= señal.umbral) estado = 'alerta'
      } else {
        // Inverso: valores bajos son malos
        if (valor <= señal.critico) estado = 'critico'
        else if (valor <= señal.umbral) estado = 'alerta'
      }
      
      return { ...señal, valor, estado }
    })

    setAlertas(nuevasAlertas)
    
    const criticas = nuevasAlertas.filter(a => a.estado === 'critico').length
    const alertasCount = nuevasAlertas.filter(a => a.estado === 'alerta').length
    const normales = nuevasAlertas.filter(a => a.estado === 'normal').length
    
    setResumen({ criticas, alertas: alertasCount, normales })
  }, [dimensiones])

  const getEstadoIcon = (estado) => {
    switch (estado) {
      case 'critico': return <AlertCircle size={16} className="text-red-500" />
      case 'alerta': return <AlertTriangle size={16} className="text-amber-500" />
      default: return <CheckCircle size={16} className="text-green-500" />
    }
  }

  const getEstadoColor = (estado) => {
    switch (estado) {
      case 'critico': return 'bg-red-50 border-red-200'
      case 'alerta': return 'bg-amber-50 border-amber-200'
      default: return 'bg-gray-50 border-gray-200'
    }
  }

  const getValorColor = (estado, tipo) => {
    if (estado === 'normal') return 'text-green-600'
    if (estado === 'alerta') return 'text-amber-600'
    return 'text-red-600'
  }

  if (!dimensiones) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-4">
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-sm font-semibold text-gray-900">Señales tempranas</h3>
          <span className="text-xs text-gray-400">F1-F6</span>
        </div>
        <p className="text-xs text-gray-500 text-center py-4">
          No hay datos de dimensiones disponibles
        </p>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
      <div className="px-4 py-3 border-b border-gray-100 bg-gray-50">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-sm font-semibold text-gray-900">Señales tempranas</h3>
            <p className="text-xs text-gray-500">F1-F6 · Dimensiones críticas</p>
          </div>
          <div className="flex gap-2">
            {resumen.criticas > 0 && (
              <span className="text-xs px-2 py-0.5 rounded-full bg-red-100 text-red-700">
                {resumen.criticas} críticas
              </span>
            )}
            {resumen.alertas > 0 && (
              <span className="text-xs px-2 py-0.5 rounded-full bg-amber-100 text-amber-700">
                {resumen.alertas} alertas
              </span>
            )}
            {resumen.normales === SEÑALES.length && (
              <span className="text-xs px-2 py-0.5 rounded-full bg-green-100 text-green-700">
                Todas normales
              </span>
            )}
          </div>
        </div>
        {centroNombre && (
          <p className="text-xs text-gray-400 mt-1">Centro: {centroNombre}</p>
        )}
      </div>
      
      <div className="divide-y divide-gray-100">
        {alertas.map((señal) => (
          <div 
            key={señal.id}
            className={cn('px-4 py-2.5 transition-colors', getEstadoColor(señal.estado))}
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                {getEstadoIcon(señal.estado)}
                <span className="text-sm font-medium text-gray-900">{señal.nombre}</span>
                <span className="text-xs text-gray-400">{señal.id}</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-16 text-right">
                  <span className={cn('text-sm font-semibold', getValorColor(señal.estado, señal.tipo))}>
                    {señal.valor.toFixed(1)}
                  </span>
                  <span className="text-xs text-gray-400">/4</span>
                </div>
                {señal.estado !== 'normal' && (
                  <div className="w-2 h-2 rounded-full animate-pulse bg-red-500" />
                )}
              </div>
            </div>
            
            {señal.estado === 'critico' && (
              <p className="text-xs text-red-600 mt-1 ml-6">
                {señal.tipo === 'directo' 
                  ? `⚠️ Valor alto (${señal.valor.toFixed(1)}). Requiere intervención inmediata.`
                  : `⚠️ Valor bajo (${señal.valor.toFixed(1)}). Mejorar ${señal.nombre.toLowerCase()} reduce riesgo.`
                }
              </p>
            )}
            {señal.estado === 'alerta' && (
              <p className="text-xs text-amber-600 mt-1 ml-6">
                {señal.tipo === 'directo'
                  ? `📈 Valor elevado (${señal.valor.toFixed(1)}). Monitorear evolución.`
                  : `📉 Valor bajo (${señal.valor.toFixed(1)}). Considerar mejora.`
                }
              </p>
            )}
          </div>
        ))}
      </div>
      
      <div className="px-4 py-2 bg-gray-50 border-t border-gray-100 text-[10px] text-gray-400">
        Basado en dimensiones CEAL-SM reales del centro de costo
      </div>
    </div>
  )
}