// frontend/src/pages/empresa/MonitoreoInteligente.jsx

import { useState, useEffect, useRef } from 'react'
import { useAuthStore } from '@/lib/store'
import { TopBar } from '@/components/shared/TopBar'
import { GraficoEvolucion24m } from '@/components/monitoreo/GraficoEvolucion24m'
import { SenalesTempranas } from '@/components/monitoreo/SenalesTempranas'
import { FichaCentroCard } from '@/components/normativo/FichaCentroCard'
import { DimensionesCriticasUnidad } from '@/components/normativo/DimensionesCriticasUnidad'
import SwarmControls from '@/components/swarm/SwarmControls'
import SwarmVisual from '@/components/swarm/SwarmVisual'
import SwarmCanvas from '@/components/swarm/SwarmCanvas'
import { useDiagnosticoUnidades, useTimeline } from '@/hooks/useMonitoreo'
import { ChevronDown, ChevronUp, Calendar, TrendingUp, Activity } from 'lucide-react'
import { cn } from '@/lib/utils'
import { useSwarmStream } from '@/hooks/useSwarmStream'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { ICDAlertas } from '@/components/icd/ICDAlertas'
import { icdApi } from '@/services/icdApi'

function debounce(func, delay) {
  let timeout;
  return function(...args) {
    const context = this;
    clearTimeout(timeout);
    timeout = setTimeout(() => func.apply(context, args), delay);
  };
}

export default function MonitoreoInteligente() {
  // ==========================================================================
  // ESTADO Y CONTEXTO
  // ==========================================================================
  
  const orgId = useAuthStore((s) => s.getOrgId())
  const contexto = useAuthStore((s) => s.contexto)
  
  const [unidadSeleccionada, setUnidadSeleccionada] = useState(null)
  const [seccionSenales, setSeccionSenales] = useState(false)
  const [seccionEncuestas, setSeccionEncuestas] = useState(false)
  const [seccionUnidades, setSeccionUnidades] = useState(true)
  const [seccionSimulador, setSeccionSimulador] = useState(false)
  
  const [factoresContrafactuales, setFactoresContrafactuales] = useState(null)
  const [centroSimulacion, setCentroSimulacion] = useState(null)
  const [centrosDisponibles, setCentrosDisponibles] = useState([])

  const [historicalSnapshots, setHistoricalSnapshots] = useState({});

  const [currentTimelineContext, setCurrentTimelineContext] = useState({
    mode: 'LIVE',
    selectedMonth: null
  });

  const [simulationSpeed, setSimulationSpeed] = useState(1);

  // ==========================================================================
  // ESTADO PARA ICD
  // ==========================================================================
  const [icdResumen, setIcdResumen] = useState(null)
  const [icdCargando, setIcdCargando] = useState(false)

  // ==========================================================================
  // PETICIONES AL BACKEND
  // ==========================================================================
  
  const { data: diagnostico } = useDiagnosticoUnidades(orgId)
  const { data: timeline } = useTimeline(orgId)
  const { snapshot: swarmSnapshot, isConnected, isPaused, isComplete, pause, resume, reset } = useSwarmStream(orgId)
  const liveMesActual = swarmSnapshot?.mes_actual || 0

  const isSimulationComplete = isComplete
  
  const debouncedMonthHover = useRef(
    debounce((month) => {
      setCurrentTimelineContext({
        mode: 'PREDICTIVE',
        selectedMonth: month
      });
    }, 200)
  ).current;

  // ==========================================================================
  // CARGAR CENTROS DE COSTO DESDE DIAGNOSTICO
  // ==========================================================================
  useEffect(() => {
    if (diagnostico?.unidades && diagnostico.unidades.length > 0) {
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

  // ==========================================================================
  // GUARDAR SNAPSHOTS HISTÓRICOS
  // ==========================================================================
  useEffect(() => {
    if (swarmSnapshot?.mes_actual && swarmSnapshot.mes_actual !== 0) {
      setHistoricalSnapshots(prev => ({
        ...prev,
        [swarmSnapshot.mes_actual]: swarmSnapshot
      }));
    }
  }, [swarmSnapshot]);

  // ==========================================================================
  // CARGA DE ICD
  // ==========================================================================
  useEffect(() => {
    const cargarICD = async () => {
      if (!orgId) return
      setIcdCargando(true)
      try {
        const response = await icdApi.getResumen(orgId)
        setIcdResumen(response.data?.data)
      } catch (error) {
        console.error('Error cargando ICD:', error)
      } finally {
        setIcdCargando(false)
      }
    }
    cargarICD()
  }, [orgId])

  // ==========================================================================
  // PROCESAMIENTO DE DATOS
  // ==========================================================================

  const unidadesRaw = diagnostico?.unidades || []
  const unidades = unidadesRaw.map(unidad => ({
    ...unidad,
    exposicion: Math.round((unidad.exposicion / 4) * 100),
    presion: Math.round(unidad.presion * 100)
  }))

  const eventos = timeline?.eventos || []

  const encuestasRealizadas = eventos.filter(e => e.tipo === 'encuesta_realizada').length
  const medidasVerificadas = eventos.filter(e => e.tipo === 'medida_verificada').length
  const unidadesEnAlerta = unidades.filter(u => u.requiere_accion).length

  const handleApplyFactors = (factores, centroId = null) => {
    console.log('[Monitoreo] Factores recibidos en padre:', factores)
    setFactoresContrafactuales(factores)
    setCentroSimulacion(centroId)
  }

  const handleSelectCentro = (centroId) => {
    const centro = unidades.find(u => u.centro_id === centroId)
    if (centro) {
      setUnidadSeleccionada(centro)
    }
  }

  // ==========================================================================
  // PANTALLA DE CARGA
  // ==========================================================================

  if (!orgId) {
    return (
      <div className="flex flex-col h-full">
        <TopBar
          titulo="Seguimiento y monitoreo"
          subtitulo="Cargando información de la organización..."
        />
        <div className="flex-1 flex items-center justify-center">
          <div className="text-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-voxmi-700 mx-auto mb-4" />
            <p className="text-gray-500">Cargando contexto de la organización...</p>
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
        titulo="Seguimiento y monitoreo"
        subtitulo="Proyección del riesgo y señales tempranas"
      />

      <div className="flex-1 overflow-auto p-6 space-y-8">

        {/* ======================================================================
             SECCIÓN 1: SWARM
        ====================================================================== */}
        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <h2 className="text-sm font-semibold text-gray-900 mb-3">Simulación de Agentes</h2>
          <div className="relative h-[600px] w-full bg-gray-50 rounded-xl border border-gray-200 overflow-hidden">
            {!isConnected && (
              <div className="absolute top-4 left-1/2 transform -translate-x-1/2 z-20 bg-amber-50 border border-amber-200 text-amber-700 px-4 py-2 rounded-full shadow-md text-sm flex items-center gap-2">
                <div className="w-2 h-2 bg-amber-500 rounded-full animate-pulse" />
                <span>Conectando al Swarm...</span>
              </div>
            )}
            {!swarmSnapshot ? (
              <div className="flex items-center justify-center h-full text-center p-4 text-gray-400">
                <div className="animate-pulse">Conectando al Swarm... Los agentes aparecerán en breve.</div>
              </div>
            ) : centrosDisponibles.length === 0 ? (
              <div className="flex items-center justify-center h-full text-center p-4 text-amber-600">
                <div>Cargando centros de costo...</div>
              </div>
            ) : (
              <SwarmCanvas
                snapshot={currentTimelineContext.mode === 'LIVE'
                  ? swarmSnapshot
                  : historicalSnapshots[currentTimelineContext.selectedMonth] || swarmSnapshot}
                centros={centrosDisponibles}
                selectedCentroId={unidadSeleccionada?.centro_id}
                onSelectCentro={handleSelectCentro}
                isConnected={isConnected}
                isSimulationComplete={isComplete}
                simulationSpeed={simulationSpeed}
              />
            )}
            <div className="absolute bottom-5 left-5 z-30 flex gap-2 bg-white/90 backdrop-blur-sm p-2 rounded-xl shadow-lg border border-gray-200">
              <button
                onClick={pause}
                disabled={!isConnected || isPaused}
                className="px-4 py-2 bg-yellow-500 text-white rounded-lg hover:bg-yellow-600 disabled:opacity-50 transition-colors"
              >
                ⏸️ Pausar
              </button>
              <button
                onClick={resume}
                disabled={!isConnected || !isPaused}
                className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 disabled:opacity-50 transition-colors"
              >
                ▶️ Reanudar
              </button>
              <button
                onClick={reset}
                disabled={!isComplete}
                className="px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 disabled:opacity-50 transition-colors"
              >
                🔄 Reset
              </button>
            </div>
          </div>
        </div>

        {/* ======================================================================
             SECCIÓN 2: GRÁFICO DE EVOLUCIÓN
        ====================================================================== */}
        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <h2 className="text-sm font-semibold text-gray-900 mb-3">Evolución 24 meses</h2>
          <GraficoEvolucion24m
            factoresAplicados={factoresContrafactuales}
            centroId={centroSimulacion}
            onMonthHover={debouncedMonthHover}
            onMouseLeave={() => {
              setCurrentTimelineContext({
                mode: 'LIVE',
                selectedMonth: null
              });
            }}
            currentMonth={currentTimelineContext.selectedMonth}
            liveMonth={liveMesActual}
          />
          {isSimulationComplete && (
            <p className="text-sm text-green-600 mt-3 text-center font-medium">
              ✅ Simulación de 24 meses finalizada. Navegue por el historial.
            </p>
          )}
          <p className="text-xs text-gray-400 mt-3 text-center">
            Pase el cursor sobre los meses del gráfico para ver la simulación en ese punto del tiempo.
          </p>
        </div>

        {/* ======================================================================
             KPIs DE ESTADO ACTUAL
        ====================================================================== */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
          <div className="bg-white rounded-xl border border-gray-200 p-4 text-center">
            <p className="text-xs text-gray-500 mb-1">Exposición actual</p>
            <p className="text-xl font-bold text-amber-600">
              {unidades.length > 0
                ? Math.round(unidades.reduce((sum, u) => sum + u.exposicion, 0) / unidades.length)
                : 0}%
            </p>
            <p className="text-[10px] text-gray-400">Nivel de riesgo</p>
          </div>

          <div className="bg-white rounded-xl border border-gray-200 p-4 text-center">
            <p className="text-xs text-gray-500 mb-1">Presión del entorno</p>
            <p className="text-xl font-bold text-gray-700">
              {unidades.length > 0
                ? Math.round(unidades.reduce((sum, u) => sum + u.presion, 0) / unidades.length)
                : 0}%
            </p>
            <p className="text-[10px] text-gray-400">Acumulación</p>
          </div>

          <div className="bg-white rounded-xl border border-gray-200 p-4 text-center">
            <p className={cn('text-xl font-bold', unidadesEnAlerta > 0 ? 'text-red-600' : 'text-green-600')}>
              {unidadesEnAlerta}
            </p>
            <p className="text-[10px] text-gray-400">de {unidades.length}</p>
          </div>

          <div className="bg-white rounded-xl border border-gray-200 p-4 text-center">
            <p className="text-xs text-gray-500 mb-1">Este mes</p>
            <div className="flex items-center justify-center gap-2 text-xs text-gray-600">
              <Calendar size={12} className="text-cyan-500" />
              <span>{encuestasRealizadas} enc.</span>
              <span>·</span>
              <TrendingUp size={12} className="text-amber-500" />
              <span>{medidasVerificadas} verif.</span>
            </div>
          </div>
        </div>

        {/* ======================================================================
             SECCIÓN 3: SEÑALES TEMPRANAS
        ====================================================================== */}
        <SenalesTempranas diagnostico={diagnostico} />

        {/* ======================================================================
             SECCIÓN 4: ICD - CONCENTRACIÓN DE RIESGO (NUEVO)
        ====================================================================== */}
        {!icdCargando && icdResumen && icdResumen.criticos > 0 && (
          <div className="bg-white rounded-xl border border-gray-200 p-4">
            <h3 className="text-sm font-semibold text-gray-900 mb-3">
              🎯 Concentración de Riesgo (ICD)
            </h3>
            <ICDAlertas 
              organizacionId={orgId} 
              onAlertaResuelta={() => {
                const recargar = async () => {
                  const response = await icdApi.getResumen(orgId)
                  setIcdResumen(response.data?.data)
                }
                recargar()
              }} 
            />
          </div>
        )}

        {!icdCargando && icdResumen && icdResumen.criticos === 0 && (
          <div className="bg-green-50 border border-green-200 rounded-lg p-4">
            <p className="text-green-700">✅ No se detectaron focos de concentración crítica en esta organización.</p>
          </div>
        )}

        {icdCargando && (
          <div className="bg-white rounded-xl border border-gray-200 p-4">
            <div className="animate-pulse flex space-x-4">
              <div className="flex-1 space-y-2">
                <div className="h-4 bg-gray-200 rounded w-3/4"></div>
                <div className="h-4 bg-gray-200 rounded w-1/2"></div>
              </div>
            </div>
          </div>
        )}

        {/* ======================================================================
             SECCIÓN 5: DIAGNÓSTICO POR UNIDAD DE ANÁLISIS
        ====================================================================== */}
        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <h2 className="text-sm font-semibold text-gray-900 mb-3">Diagnóstico por unidad de análisis</h2>
          {unidades.length === 0 ? (
            <p className="text-sm text-gray-500 text-center py-4">
              No hay unidades de análisis disponibles.
            </p>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {unidades.map(u => (
                <FichaCentroCard
                  key={u.centro_id}
                  centro={u}
                  seleccionado={unidadSeleccionada?.centro_id === u.centro_id}
                  onClick={setUnidadSeleccionada}
                />
              ))}
            </div>
          )}
          {unidadSeleccionada && (
            <DimensionesCriticasUnidad unidad={unidadSeleccionada} />
          )}
        </div>

        {/* ======================================================================
             ENCUESTAS DE SEGUIMIENTO
        ====================================================================== */}
        <div className="bg-white rounded-xl border border-gray-200">
          <button
            onClick={() => setSeccionEncuestas(!seccionEncuestas)}
            className="w-full flex items-center justify-between px-5 py-4 text-left"
          >
            <h2 className="text-sm font-semibold text-gray-900">Encuestas de seguimiento</h2>
            {seccionEncuestas ? <ChevronUp size={16} className="text-gray-400" /> : <ChevronDown size={16} className="text-gray-400" />}
          </button>

          {seccionEncuestas && (
            <div className="px-5 pb-4">
              {eventos.length === 0 ? (
                <p className="text-sm text-gray-500 text-center py-4">
                  Sin eventos registrados aún.
                </p>
              ) : (
                <div className="space-y-2">
                  {eventos.slice(-10).reverse().map((evt, i) => (
                    <div key={i} className="flex items-center gap-3 py-2 border-b border-gray-100 last:border-0">
                      <div className={cn('w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0',
                        evt.tipo === 'encuesta_realizada' ? 'bg-cyan-100 text-cyan-700' :
                        evt.tipo === 'medida_verificada' ? 'bg-green-100 text-green-700' :
                        'bg-amber-100 text-amber-700'
                      )}>
                        {evt.tipo === 'encuesta_realizada' ? <Calendar size={14} /> :
                         evt.tipo === 'medida_verificada' ? <TrendingUp size={14} /> :
                         <Activity size={14} />}
                      </div>
                      <div className="flex-1">
                        <p className="text-sm text-gray-700">{evt.descripcion}</p>
                        <p className="text-xs text-gray-400">{evt.fecha}</p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>

        {/* ======================================================================
             MENSAJE ACLARATORIO
        ====================================================================== */}
        <div className="pt-2 border-t border-gray-100">
          <p className="text-xs text-gray-400 text-center leading-relaxed">
            Esta proyección es una estimación orientadora basada en el comportamiento
            observado y los datos de la organización. Los resultados reales dependen
            de la implementación efectiva de las acciones acordadas. No reemplaza
            el Protocolo MINSAL ni el Manual SUSESO.
          </p>
        </div>
      </div>
    </div>
  )
}