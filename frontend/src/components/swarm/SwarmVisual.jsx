// frontend/src/components/swarm/SwarmVisual.jsx
// Visualización de centros de costo como burbujas interactivas

import { useState, useEffect } from 'react'
import { useAuthStore } from '@/lib/store'
import { cn } from '@/lib/utils'

// Colores según estado R1-R5 (MT Capítulo 11)
const COLORES_ESTADO = {
  'R1_NORMAL': '#22c55e',        // Verde - Sin riesgo significativo
  'R2_INICIPIENTE': '#eab308',   // Amarillo - Señal de alerta temprana
  'R3_SEDIMENTANDO': '#f97316',  // Naranja - Riesgo activo
  'R4_NORMATIVO': '#ef4444',     // Rojo - Riesgo crítico
  'R4_NORMATIVO_CRITICO': '#dc2626', // Rojo oscuro - Riesgo crítico urgente
  'R5_RECUPERACION': '#06b6d4',  // Cian - En recuperación
  'R0_ESTABLE': '#22c55e',       // Verde - Estable
  'R1_ALERTA': '#eab308',        // Amarillo - Alerta
  'R2_CONTAGIO': '#f97316',      // Naranja - Contagio
}

// Mapeo de nombres amigables para tooltips
const NOMBRES_ESTADO = {
  'R1_NORMAL': 'Sin riesgo significativo',
  'R2_INICIPIENTE': 'Señal de alerta temprana',
  'R3_SEDIMENTANDO': 'Riesgo activo',
  'R4_NORMATIVO': 'Riesgo crítico',
  'R4_NORMATIVO_CRITICO': 'Riesgo crítico urgente',
  'R5_RECUPERACION': 'En recuperación',
  'R0_ESTABLE': 'Estable',
  'R1_ALERTA': 'Alerta',
  'R2_CONTAGIO': 'Contagio',
}

export default function SwarmVisual({ 
  centros, 
  onSelectCentro, 
  selectedCentroId,
  factoresActivos,
  className 
}) {
  const orgId = useAuthStore((s) => s.getOrgId())
  const [centrosConDatos, setCentrosConDatos] = useState([])

  useEffect(() => {
    if (centros && centros.length > 0) {
      // Enriquecer centros con datos de estado si es necesario
      const enriched = centros.map(centro => ({
        ...centro,
        color: COLORES_ESTADO[centro.estado] || '#6b7280',
        estadoNombre: NOMBRES_ESTADO[centro.estado] || centro.estado || 'Sin datos'
      }))
      setCentrosConDatos(enriched)
    }
  }, [centros])

  // Calcular tamaño máximo para escalar burbujas
  const maxDotacion = centrosConDatos.length > 0 
    ? Math.max(...centrosConDatos.map(c => c.dotacion || 0)) 
    : 1

  if (!centrosConDatos || centrosConDatos.length === 0) {
    return (
      <div className="bg-gray-50 rounded-xl border border-gray-200 p-8 text-center">
        <p className="text-gray-500">No hay centros de costo disponibles</p>
        <p className="text-xs text-gray-400 mt-1">Cargue centros de costo para visualizar</p>
      </div>
    )
  }

  return (
    <div className={cn("bg-gray-50 rounded-xl border border-gray-200 p-6", className)}>
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold text-gray-900">Centros de costo</h3>
        {factoresActivos && Object.keys(factoresActivos).length > 0 && (
          <span className="text-xs text-cyan-600 bg-cyan-50 px-2 py-1 rounded-full">
            Simulación activa
          </span>
        )}
      </div>
      
      <div className="flex flex-wrap justify-center gap-6">
        {centrosConDatos.map(centro => {
          // Tamaño según dotación (entre 60 y 140px)
          const size = Math.max(60, Math.min(140, 60 + (centro.dotacion / maxDotacion) * 80))
          const estadoColor = centro.color
          const isSelected = selectedCentroId === centro.centro_id || selectedCentroId === centro.id
          const exposicion = centro.exposicion || 0
          
          return (
            <button
              key={centro.centro_id || centro.id}
              onClick={() => onSelectCentro?.(centro.centro_id || centro.id)}
              className="relative flex flex-col items-center transition-transform hover:scale-105 focus:outline-none focus:ring-2 focus:ring-cyan-400 rounded-lg"
              style={{ width: size, height: size }}
              title={`${centro.nombre}: ${exposicion}% exposición - ${centro.estadoNombre}`}
            >
              {/* Burbuja principal */}
              <div
                className={`
                  rounded-full flex items-center justify-center
                  transition-all duration-200 cursor-pointer
                  ${isSelected ? 'ring-4 ring-cyan-400 shadow-lg' : 'hover:shadow-md'}
                `}
                style={{
                  width: size,
                  height: size,
                  backgroundColor: estadoColor,
                  opacity: 0.85
                }}
              >
                <span className="text-white font-bold text-lg">
                  {Math.round(exposicion)}%
                </span>
              </div>
              
              {/* Nombre del centro */}
              <span className="mt-2 text-xs font-medium text-gray-700 text-center max-w-[100px]">
                {centro.nombre}
              </span>
              
              {/* Dotación */}
              <span className="text-[10px] text-gray-400">
                {centro.dotacion} trab.
              </span>
              
              {/* Estado (tooltip visual) */}
              <div className="absolute -bottom-6 left-1/2 transform -translate-x-1/2 opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none">
                <div className="bg-gray-800 text-white text-xs rounded py-1 px-2 whitespace-nowrap">
                  {centro.estadoNombre}
                </div>
              </div>
              
              {/* Indicador de selección */}
              {isSelected && (
                <div className="absolute -top-1 -right-1 w-4 h-4 bg-cyan-500 rounded-full animate-pulse" />
              )}
              
              {/* Indicador de factores activos */}
              {factoresActivos && Object.keys(factoresActivos).length > 0 && isSelected && (
                <div className="absolute -bottom-8 left-1/2 transform -translate-x-1/2">
                  <span className="text-[10px] text-cyan-600 bg-cyan-50 px-1.5 py-0.5 rounded-full whitespace-nowrap">
                    Factores aplicados
                  </span>
                </div>
              )}
            </button>
          )
        })}
      </div>
      
      {/* Leyenda de estados */}
      <div className="mt-6 pt-4 border-t border-gray-200">
        <p className="text-xs text-gray-500 mb-2">Leyenda de estados</p>
        <div className="flex flex-wrap gap-3">
          <div className="flex items-center gap-1.5">
            <div className="w-3 h-3 rounded-full bg-green-500" />
            <span className="text-xs text-gray-600">Sin riesgo</span>
          </div>
          <div className="flex items-center gap-1.5">
            <div className="w-3 h-3 rounded-full bg-yellow-500" />
            <span className="text-xs text-gray-600">Alerta temprana</span>
          </div>
          <div className="flex items-center gap-1.5">
            <div className="w-3 h-3 rounded-full bg-orange-500" />
            <span className="text-xs text-gray-600">Riesgo activo</span>
          </div>
          <div className="flex items-center gap-1.5">
            <div className="w-3 h-3 rounded-full bg-red-500" />
            <span className="text-xs text-gray-600">Riesgo crítico</span>
          </div>
          <div className="flex items-center gap-1.5">
            <div className="w-3 h-3 rounded-full bg-cyan-500" />
            <span className="text-xs text-gray-600">En recuperación</span>
          </div>
        </div>
      </div>
    </div>
  )
}