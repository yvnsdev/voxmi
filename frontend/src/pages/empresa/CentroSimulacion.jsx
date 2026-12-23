// frontend/src/pages/empresa/CentroSimulacion.jsx

import { useState, useEffect } from 'react'
import { useAuthStore } from '@/lib/store'
import { TopBar } from '@/components/shared/TopBar'
import SwarmVisual from '@/components/swarm/SwarmVisual'
import SwarmControls from '@/components/swarm/SwarmControls'
import AlertasPanel from '@/components/simulacion/AlertasPanel'
import ImpactoEconomico from '@/components/simulacion/ImpactoEconomico'
import ReporteSimulacion from '@/components/simulacion/ReporteSimulacion'
import { GraficoEvolucion24m } from '@/components/monitoreo/GraficoEvolucion24m'
import { useDiagnosticoUnidades, useTimeline } from '@/hooks/useMonitoreo'
import { useProyeccionContrafactica } from '@/hooks/useMonitoreo'
import { ChevronDown, ChevronUp } from 'lucide-react'
import { cn } from '@/lib/utils'

/**
 * CentroSimulacion - Capa Analítica de VoxMi
 * 
 * Estructura:
 * - SwarmVisual: Visualización de centros como burbujas interactivas
 * - SwarmControls: Panel de simulación contrafáctica
 * - GraficoProyeccion: Evolución IEP/IGR con anticipación
 * - AlertasPanel: Señales F1-F6 basadas en dimensiones CEAL-SM
 * - ImpactoEconomico: ROI y costos proyectados
 * - ReporteSimulacion: Resumen ejecutivo de la simulación
 */
export default function CentroSimulacion() {
  // ==========================================================================
  // ESTADO Y CONTEXTO
  // ==========================================================================
  
  const orgId = useAuthStore((s) => s.getOrgId())
  const contexto = useAuthStore((s) => s.contexto)
  
  // Estados locales
  const [unidadSeleccionada, setUnidadSeleccionada] = useState(null)
  const [seccionReporte, setSeccionReporte] = useState(false)
  
  // Estado para simulación contrafáctica
  const [factoresContrafactuales, setFactoresContrafactuales] = useState(null)
  const [centroSimulacion, setCentroSimulacion] = useState(null)
  const [centrosDisponibles, setCentrosDisponibles] = useState([])
  const [ultimaSimulacion, setUltimaSimulacion] = useState(null)
  const [anticipacionInfo, setAnticipacionInfo] = useState(null)
  
  // Estado para dimensiones activas (señales tempranas)
  const [dimensionesActivas, setDimensionesActivas] = useState(null)
  const [centroNombreActivo, setCentroNombreActivo] = useState(null)

  // ==========================================================================
  // DATOS DESDE BACKEND
  // ==========================================================================
  
  const isLoadingContexto = !contexto
  const { data: diagnostico, isLoading: isLoadingDiagnostico } = 
    useDiagnosticoUnidades(isLoadingContexto ? null : orgId)
  const { data: timeline } = useTimeline(isLoadingContexto ? null : orgId)
  const { proyeccion, isLoading: isLoadingProyeccion, ejecutarSimulacion } = 
    useProyeccionContrafactica()

  // ==========================================================================
  // PROCESAMIENTO DE DATOS
  // ==========================================================================
  
  const unidadesRaw = diagnostico?.unidades || []
  const unidades = unidadesRaw.map(unidad => ({
    ...unidad,
    exposicion: Math.round((unidad.exposicion / 4) * 100),
    presion: Math.round(unidad.presion * 100)
  }))

  // Extraer centros disponibles para el selector
  useEffect(() => {
    if (diagnostico?.unidades) {
      const centros = diagnostico.unidades.map(u => ({
        id: u.centro_id,
        nombre: u.nombre,
        dotacion: u.dotacion,
        exposicion: Math.round((u.exposicion / 4) * 100),
        estado: u.estado_codigo
      }))
      setCentrosDisponibles(centros)
    }
  }, [diagnostico])

  // Actualizar dimensiones activas cuando cambia el centro seleccionado
  useEffect(() => {
    if (centroSimulacion && diagnostico?.unidades) {
      const centro = diagnostico.unidades.find(u => u.centro_id === centroSimulacion)
      if (centro) {
        // Extraer dimensiones del centro (desde diagnostico o desde endpoint específico)
        // Las dimensiones vienen en el campo 'dimensiones' de cada unidad
        if (centro.dimensiones) {
          setDimensionesActivas(centro.dimensiones)
          setCentroNombreActivo(centro.nombre)
        } else {
          // Si no hay dimensiones, usar valores por defecto
          setDimensionesActivas(null)
          setCentroNombreActivo(centro.nombre)
        }
      }
    } else if (!centroSimulacion && diagnostico?.unidades && diagnostico.unidades.length > 0) {
      // Si no hay centro seleccionado, usar el primer centro
      const primerCentro = diagnostico.unidades[0]
      if (primerCentro.dimensiones) {
        setDimensionesActivas(primerCentro.dimensiones)
        setCentroNombreActivo(primerCentro.nombre)
      }
    }
  }, [centroSimulacion, diagnostico])

  // ==========================================================================
  // MANEJADORES
  // ==========================================================================
  
  const handleApplyFactors = (factores, centroId = null) => {
    setFactoresContrafactuales(factores)
    setCentroSimulacion(centroId)
    
    // Ejecutar simulación contrafáctica
    if (orgId) {
      ejecutarSimulacion(orgId, factores, centroId)
    }
    
    // Guardar última simulación para el reporte
    setUltimaSimulacion({
      factores,
      centroId,
      timestamp: new Date().toISOString()
    })
  }

  const handleSelectCentro = (centroId) => {
    setCentroSimulacion(centroId)
    const centro = unidades.find(u => u.centro_id === centroId)
    if (centro) {
      setUnidadSeleccionada(centro)
    }
  }

  const handleAnticipacionCalculada = (info) => {
    setAnticipacionInfo(info)
  }

  // ==========================================================================
  // PANTALLA DE CARGA
  // ==========================================================================
  
  if (isLoadingContexto || isLoadingDiagnostico) {
    return (
      <div className="flex flex-col h-full">
        <TopBar
          titulo="Centro de Simulación"
          subtitulo="Cargando información..."
        />
        <div className="flex-1 flex items-center justify-center">
          <div className="text-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-voxmi-700 mx-auto mb-4" />
            <p className="text-gray-500">Cargando datos del usuario...</p>
          </div>
        </div>
      </div>
    )
  }

  // ==========================================================================
  // RENDER PRINCIPAL
  // ==========================================================================
  
  return (
    <div className="flex flex-col h-full">
      <TopBar
        titulo="Centro de Simulación"
        subtitulo="Simula escenarios y visualiza el impacto predictivo"
      />

      <div className="flex-1 overflow-auto p-6 space-y-6">
        
        {/* ======================================================================
             SWARM VISUAL + CONTROLES (fila superior)
        ====================================================================== */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          
          {/* SwarmVisual - ocupa 2/3 */}
          <div className="lg:col-span-2">
            <SwarmVisual 
              centros={centrosDisponibles}
              onSelectCentro={handleSelectCentro}
              selectedCentroId={centroSimulacion}
              factoresActivos={factoresContrafactuales}
            />
          </div>
          
          {/* SwarmControls - ocupa 1/3 */}
          <div>
            <SwarmControls 
              onApplyFactors={handleApplyFactors}
              centrosDisponibles={centrosDisponibles}
              onCentroChange={setCentroSimulacion}
            />
          </div>
        </div>

        {/* ======================================================================
             GRÁFICO DE PROYECCIÓN
        ====================================================================== */}
        <GraficoEvolucion24m 
          factoresAplicados={factoresContrafactuales}
          centroId={centroSimulacion}
          onAnticipacionCalculada={handleAnticipacionCalculada}
        />

        {/* ======================================================================
             FILA DE MÉTRICAS: Alertas + Impacto Económico
        ====================================================================== */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          
          {/* AlertasPanel - Señales F1-F6 */}
          <AlertasPanel 
            dimensiones={dimensionesActivas}
            centroId={centroSimulacion}
            centroNombre={centroNombreActivo}
          />
          
          {/* ImpactoEconomico - ROI */}
          <ImpactoEconomico 
            factoresAplicados={factoresContrafactuales}
            centroId={centroSimulacion}
            anticipacion={anticipacionInfo}
          />
        </div>

        {/* ======================================================================
             REPORTE DE SIMULACIÓN (expandible)
        ====================================================================== */}
        <div className="bg-white rounded-xl border border-gray-200">
          <button
            onClick={() => setSeccionReporte(!seccionReporte)}
            className="w-full flex items-center justify-between px-5 py-4 text-left"
          >
            <h2 className="text-sm font-semibold text-gray-900">Reporte de simulación</h2>
            {seccionReporte ? <ChevronUp size={16} className="text-gray-400" /> : <ChevronDown size={16} className="text-gray-400" />}
          </button>
          
          {seccionReporte && (
            <div className="px-5 pb-4">
              <ReporteSimulacion 
                factoresAplicados={factoresContrafactuales}
                centroId={centroSimulacion}
                anticipacion={anticipacionInfo}
                ultimaSimulacion={ultimaSimulacion}
                diagnostico={diagnostico}
              />
            </div>
          )}
        </div>

        {/* ======================================================================
             MENSAJE ACLARATORIO
        ====================================================================== */}
        <div className="pt-2 border-t border-gray-100">
          <p className="text-xs text-gray-400 text-center leading-relaxed">
            Esta simulación es una estimación orientadora basada en los datos reales de la organización.
            Los resultados predictivos se calculan en base a modelos ABM calibrados con CEAL-SM.
          </p>
        </div>
      </div>
    </div>
  )
}