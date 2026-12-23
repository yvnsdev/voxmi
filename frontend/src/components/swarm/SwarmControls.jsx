// frontend/src/components/swarm/SwarmControls.jsx

import { useState, useEffect } from "react"

const DIMENSIONES = [
  { id: "CT", nombre: "Carga de trabajo", tipo: "directo", min: -0.5, max: 0.5, default: 0 },
  { id: "QL", nombre: "Calidad de liderazgo", tipo: "inverso", min: -0.3, max: 0.3, default: 0 },
  { id: "CR", nombre: "Conflicto de rol", tipo: "directo", min: -0.2, max: 0.5, default: 0 },
  { id: "VA", nombre: "Violencia y acoso", tipo: "directo", min: -0.1, max: 0.6, default: 0 },
  { id: "RC", nombre: "Reconocimiento", tipo: "inverso", min: -0.3, max: 0.3, default: 0 },
  { id: "VU", nombre: "Vulnerabilidad", tipo: "directo", min: -0.2, max: 0.4, default: 0 }
]

// Centros de costo disponibles (se cargarán dinámicamente)
const CENTROS = [
  { id: null, nombre: "Toda la empresa" }
]

export default function SwarmControls({ onApplyFactors, centrosDisponibles = [], onCentroChange }) {
  const [factores, setFactores] = useState({})
  const [isOpen, setIsOpen] = useState(false)
  const [centroSeleccionado, setCentroSeleccionado] = useState(null)

  useEffect(() => {
    const inicial = {}
    DIMENSIONES.forEach(d => {
      inicial[d.id] = d.default
    })
    setFactores(inicial)
  }, [])

  const handleChange = (dimId, value) => {
    setFactores(prev => ({ ...prev, [dimId]: parseFloat(value) }))
  }

  const handleCentroChange = (centroId) => {
    setCentroSeleccionado(centroId)
    if (onCentroChange) {
      onCentroChange(centroId)
    }
  }

  const handleApply = () => {
    const directos = {}
    const inversos = {}
    
    DIMENSIONES.forEach(dim => {
      const valor = factores[dim.id] || 0
      if (valor !== 0) {
        const factor = 1 + valor
        if (dim.tipo === "directo") {
          directos[dim.id] = factor
        } else {
          inversos[dim.id] = factor
        }
      }
    })
    
    console.log('Enviando factores:', { directos, inversos }, centroSeleccionado)
    // Aplicar factores al centro seleccionado (o a toda la empresa si null)
    onApplyFactors({ directos, inversos }, centroSeleccionado)
  }

  const handleReset = () => {
    const reset = {}
    DIMENSIONES.forEach(d => {
      reset[d.id] = d.default
    })
    setFactores(reset)
    onApplyFactors({ directos: {}, inversos: {} }, centroSeleccionado)
  }

  // Combinar centros disponibles con la opción "Toda la empresa"
  const todosLosCentros = [
    { id: null, nombre: "🏢 Toda la empresa" },
    ...(centrosDisponibles || [])
  ]

  return (
    <div className="fixed bottom-5 right-5 z-40">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="bg-cyan-600 hover:bg-cyan-700 text-white px-4 py-2 rounded-lg shadow-lg flex items-center gap-2"
      >
        ⚙️ {isOpen ? "Ocultar controles" : "Simular escenarios"}
      </button>
      
      {isOpen && (
        <div className="absolute bottom-14 right-0 w-96 bg-white rounded-xl shadow-xl border border-gray-200 p-4">
          <h3 className="font-semibold text-gray-800 mb-3">Simulador contrafáctico</h3>
          
          {/* Selector de centro de costo */}
          {todosLosCentros.length > 1 && (
            <div className="mb-4 p-3 bg-gray-50 rounded-lg">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Aplicar cambios a:
              </label>
              <select
                value={centroSeleccionado || ''}
                onChange={(e) => handleCentroChange(e.target.value || null)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm"
              >
                {todosLosCentros.map(centro => (
                  <option key={centro.id || 'todos'} value={centro.id || ''}>
                    {centro.nombre}
                  </option>
                ))}
              </select>
              <p className="text-xs text-gray-400 mt-1">
                {centroSeleccionado 
                  ? "Los cambios afectarán solo este centro" 
                  : "Los cambios afectarán a toda la organización"}
              </p>
            </div>
          )}
          
          {/* Sliders de dimensiones */}
          {DIMENSIONES.map(dim => (
            <div key={dim.id} className="mb-3">
              <div className="flex justify-between text-sm mb-1">
                <span className="text-gray-600">{dim.nombre}</span>
                <span className="text-cyan-600 font-medium">
                  {(factores[dim.id] * 100).toFixed(0)}%
                </span>
              </div>
              <input
                type="range"
                min={dim.min * 100}
                max={dim.max * 100}
                step={5}
                value={(factores[dim.id] || 0) * 100}
                onChange={(e) => handleChange(dim.id, e.target.value / 100)}
                className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
              />
              <div className="flex justify-between text-xs text-gray-400 mt-1">
                <span>{dim.min * 100}%</span>
                <span>{dim.max * 100}%</span>
              </div>
            </div>
          ))}
          
          <div className="flex gap-2 mt-4">
            <button
              onClick={handleApply}
              className="flex-1 bg-green-600 hover:bg-green-700 text-white py-2 rounded-lg text-sm font-medium"
            >
              Aplicar simulación
            </button>
            <button
              onClick={handleReset}
              className="flex-1 bg-gray-200 hover:bg-gray-300 text-gray-700 py-2 rounded-lg text-sm font-medium"
            >
              Restablecer
            </button>
          </div>
          
          <p className="text-xs text-gray-400 mt-3 text-center">
            Simula el impacto de cambios organizacionales en la proyección de riesgo
          </p>
        </div>
      )}
    </div>
  )
}