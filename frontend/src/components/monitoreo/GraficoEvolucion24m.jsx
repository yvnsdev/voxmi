// frontend/src/components/monitoreo/GraficoEvolucion24m.jsx

import { useState, useEffect, useRef } from 'react'
import { useEvolucion24M } from '@/hooks/useMonitoreo'
import { useAuthStore } from '@/lib/store'
import { Skeleton } from '@/components/ui/skeleton'
import { LineChart, Line, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine, Legend, ComposedChart } from 'recharts'
import { cn } from '@/lib/utils'
import { Calendar, Activity, AlertTriangle, TrendingUp, TrendingDown, Minus } from 'lucide-react'

const COLOR_IEP = '#F59E0B'
const COLOR_IGR = '#EF4444'
const COLOR_IEP_PUNTO = '#F59E0B'
const COLOR_IGR_LINEA = '#EF4444'
const COLORES_UNIDAD = ['#F59E0B', '#EF4444', '#8B5CF6', '#10B981', '#3B82F6']

// Umbrales MT
const UMBRAL_IEP = 2.371
const UMBRAL_IGR = 0.275

function normalizarIEP(v) { return ((v - 1.0) / 3.0) * 100 }
function normalizarIGR(v) { return v * 100 }

function TooltipUnificado({ active, payload, eventos, anticipacion }) {
  if (!active || !payload?.length) return null
  
  const d = payload[0]?.payload
  const evts = (eventos || []).filter(e => e.mes === d?.mes)
  
  // Encontrar valores de IEP y IGR
  const iepData = payload.find(p => p.dataKey === 'iep')
  const igrData = payload.find(p => p.dataKey === 'igr')
  
  return (
    <div className="bg-white border border-gray-200 rounded-xl p-4 shadow-lg min-w-[260px]">
      <p className="text-xs font-semibold text-gray-900 mb-2">Mes {d?.mes}</p>
      
      {iepData && (
        <div className="flex items-center justify-between gap-4 mt-1">
          <span className="text-xs text-gray-500">Exposición (IEP)</span>
          <span className="text-xs font-semibold" style={{ color: COLOR_IEP }}>{Number(iepData.value).toFixed(0)}%</span>
        </div>
      )}
      
      {igrData && (
        <div className="flex items-center justify-between gap-4 mt-1">
          <span className="text-xs text-gray-500">Presión (IGR)</span>
          <span className="text-xs font-semibold" style={{ color: COLOR_IGR }}>{Number(igrData.value).toFixed(0)}%</span>
        </div>
      )}
      
      {d?.iep_supera_umbral && (
        <div className="mt-2 pt-2 border-t border-gray-100">
          <div className="flex items-center gap-1 text-xs text-red-600">
            <AlertTriangle size={10} />
            IEP supera umbral en este mes
          </div>
        </div>
      )}
      
      {d?.igr_supera_umbral && (
        <div className="flex items-center gap-1 text-xs text-orange-600">
          <AlertTriangle size={10} />
          IGR supera umbral en este mes
        </div>
      )}
      
      {anticipacion && anticipacion.mes_iep && anticipacion.mes_igr && (
        <div className="mt-2 pt-2 border-t border-gray-100">
          <div className="text-xs text-cyan-600 font-medium">
            ⚡ Anticipación: {anticipacion.meses} meses
          </div>
          <div className="text-xs text-gray-500">
            IEP detecta en mes {anticipacion.mes_iep}, IGR en mes {anticipacion.mes_igr}
          </div>
        </div>
      )}
      
      {evts.length > 0 && (
        <div className="mt-2 pt-2 border-t border-gray-100">
          {evts.map((e, i) => (
            <div key={i} className="flex items-center gap-1 text-xs text-gray-600 mt-1">
              {e.tipo === 'encuesta' ? <Calendar size={10} className="text-cyan-500" /> : <Activity size={10} className="text-amber-500" />}
              {e.descripcion}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

// Nuevas props para la Fase 4: onMonthHover, onMouseLeave, currentMonth, liveMonth
export function GraficoEvolucion24m({
  factoresAplicados,
  centroId,
  onAnticipacionCalculada,
  onMonthHover, // Nueva prop para hover
  onMouseLeave, // Nueva prop para mouse leave
  currentMonth, // Nuevo prop para el mes seleccionado por hover/clic
  liveMonth,    // Nuevo prop para el mes actual en modo LIVE
}) {
  const orgId = useAuthStore((s) => s.getOrgId())
  const { data, isLoading, refetch } = useEvolucion24M(orgId)
  const [unidadActiva, setUnidadActiva] = useState(centroId || 'todas')
  const [mostrarConMedidas, setMostrarConMedidas] = useState(false)
  const [isSimulating, setIsSimulating] = useState(false)
  const [proyeccionContrafactica, setProyeccionContrafactica] = useState(null)
  const [anticipacion, setAnticipacion] = useState(null)
  const graficoRef = useRef(null)
  const isHoveredRef = useRef(false); // Para controlar el estado de hover

  // Calcular anticipación IEP → IGR
  const calcularAnticipacion = (evolucion) => {
    let mesIep = null
    let mesIgr = null
    
    for (let i = 0; i < evolucion.length; i++) {
      const punto = evolucion[i]
      const iepNormalizado = normalizarIEP(punto.exposicion)
      const igrNormalizado = normalizarIGR(punto.presion)
      
      if (mesIep === null && iepNormalizado >= 50) { // 50% = umbral 2.371 en escala 1-4
        mesIep = punto.mes
      }
      if (mesIgr === null && igrNormalizado >= 27.5) { // 27.5% = umbral 0.275
        mesIgr = punto.mes
      }
    }
    
    const anticipacionMeses = mesIgr && mesIep ? mesIgr - mesIep : null
    
    const resultado = {
      mes_iep: mesIep,
      mes_igr: mesIgr,
      meses: anticipacionMeses
    }
    
    setAnticipacion(resultado)
    if (onAnticipacionCalculada) {
      onAnticipacionCalculada(resultado)
    }
    
    return resultado
  }

  useEffect(() => {
    if (factoresAplicados && orgId && Object.keys(factoresAplicados).length > 0) {
      aplicarSimulacionContrafactica()
    }
  }, [factoresAplicados, centroId, orgId])

  const aplicarSimulacionContrafactica = async () => {
    setIsSimulating(true)
    try {
      const auth = JSON.parse(localStorage.getItem('voxmi-auth'))
      const token = auth?.state?.accessToken
      
      if (!token) return
      
      const response = await fetch(`/simulacion/proyeccion/${orgId}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          centro_id: centroId,
          factores: factoresAplicados,
          meses: 24
        })
      })
      
      const result = await response.json()
      if (result.success) {
        setProyeccionContrafactica(result.data.proyeccion)
        calcularAnticipacion(result.data.proyeccion)
      }
    } catch (error) {
      console.error('[Grafico] Error en simulación:', error)
    } finally {
      setIsSimulating(false)
    }
  }

  useEffect(() => {
    if (!factoresAplicados || Object.keys(factoresAplicados).length === 0) {
      setProyeccionContrafactica(null)
      if (data?.sin_medidas?.evolucion) {
        calcularAnticipacion(data.sin_medidas.evolucion)
      }
    }
  }, [factoresAplicados, data])

  useEffect(() => {
    if (graficoRef.current) {
      graficoRef.current.style.opacity = '0'
      setTimeout(() => {
        if (graficoRef.current) graficoRef.current.style.opacity = '1'
      }, 150)
    }
  }, [unidadActiva, mostrarConMedidas, factoresAplicados])

  if (isLoading && !data) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <Skeleton className="h-5 w-48 mb-4" />
        <Skeleton className="h-[400px] w-full rounded-lg" />
      </div>
    )
  }

  if (!data?.disponible) {
    return (
      <div className="bg-white rounded-xl border border-gray-200">
        <div className="px-5 py-4 border-b border-gray-100">
          <h2 className="text-sm font-semibold text-gray-900">Proyección del riesgo</h2>
        </div>
        <div className="p-8 text-center">
          <Activity size={28} className="text-gray-400 mx-auto mb-4" />
          <p className="text-sm text-gray-500">No hay datos de evolución disponibles.</p>
          <p className="text-xs text-gray-400 mt-1">Ejecute una simulación para generar proyecciones</p>
        </div>
      </div>
    )
  }

  const centros = data.centros || []
  const eventos = data.eventos || []
  
  let evolucionBase = mostrarConMedidas && data.con_medidas ? data.con_medidas.evolucion : data.sin_medidas.evolucion
  const evolucion = proyeccionContrafactica || evolucionBase

  // Calcular anticipación si no se ha calculado
  if (!anticipacion && evolucion && !proyeccionContrafactica) {
    calcularAnticipacion(evolucion)
  }

  const chartData = evolucion.map((p, idx) => {
    const iepNormalizado = normalizarIEP(p.exposicion)
    const igrNormalizado = normalizarIGR(p.presion)
    
    return {
      mes: p.mes,
      mes_label: 'M' + p.mes,
      iep: iepNormalizado,
      igr: igrNormalizado,
      iep_supera_umbral: iepNormalizado >= 50,
      igr_supera_umbral: igrNormalizado >= 27.5
    }
  })

  const isShowingSimulation = proyeccionContrafactica !== null
  const anticipacionMeses = anticipacion?.meses

  return (
    <div className="bg-white rounded-xl border border-gray-200">
      <div className="px-5 py-4 border-b border-gray-100">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <div>
            <h2 className="text-sm font-semibold text-gray-900">
              Proyección del riesgo
              {isSimulating && <span className="ml-2 text-xs text-cyan-500 animate-pulse">(simulando...)</span>}
              {isShowingSimulation && !isSimulating && <span className="ml-2 text-xs text-green-600">(simulación activa)</span>}
            </h2>
            <p className="text-xs text-gray-400 mt-0.5">
              ● IEP (Exposición) puntos mensuales · ─── IGR (Presión) evolución
            </p>
            {anticipacionMeses !== null && anticipacionMeses > 0 && (
              <p className="text-xs text-cyan-600 mt-1">
                ⚡ Anticipación: IEP detecta {anticipacion.meses} meses antes que IGR
              </p>
            )}
          </div>
          {data.con_medidas && !isShowingSimulation && (
            <button 
              onClick={() => setMostrarConMedidas(!mostrarConMedidas)}
              className={cn('text-xs px-3 py-1.5 rounded-lg border transition-colors',
                mostrarConMedidas ? 'bg-green-50 text-green-700 border-green-200' : 'text-gray-500 border-gray-200'
              )}
            >
              {mostrarConMedidas ? '✓ Con medidas' : 'Sin medidas'}
            </button>
          )}
          {isShowingSimulation && (
            <button 
              onClick={() => setProyeccionContrafactica(null)}
              className="text-xs px-3 py-1.5 rounded-lg border bg-amber-50 text-amber-700 border-amber-200"
            >
              Volver a base
            </button>
          )}
        </div>
        
        {/* Selector de unidad (centro de costo) */}
        {centros.length > 0 && !isShowingSimulation && (
          <div className="flex gap-1.5 mt-3 flex-wrap">
            <button 
              onClick={() => setUnidadActiva('todas')}
              className={cn('text-xs px-3 py-1.5 rounded-full border transition-colors',
                unidadActiva === 'todas' ? 'bg-voxmi-700 text-white border-voxmi-700' : 'text-gray-500 border-gray-200'
              )}
            >
              Toda la empresa
            </button>
            {centros.map((c, i) => (
              <button 
                key={c.id} 
                onClick={() => setUnidadActiva(c.id)}
                className={cn('text-xs px-3 py-1.5 rounded-full border transition-colors',
                  unidadActiva === c.id ? 'text-white border-transparent' : 'text-gray-500 border-gray-200'
                )}
                style={unidadActiva === c.id ? { backgroundColor: COLORES_UNIDAD[i % COLORES_UNIDAD.length] } : {}}
              >
                {c.nombre}
              </button>
            ))}
          </div>
        )}
      </div>

      <div className="p-5" ref={graficoRef}
           onMouseLeave={() => { // Propagación de evento onMouseLeave
             isHoveredRef.current = false;
             onMouseLeave?.();
           }}
      >
        <ResponsiveContainer width="100%" height={400}>
          <ComposedChart
            data={chartData}
            margin={{ top: 10, right: 30, left: 10, bottom: 10 }}
            onMouseMove={(state) => { // Propagación de evento onMonthHover (con mes) y debounce
              if (state.isTooltipActive && state.activePayload?.length && !isHoveredRef.current) {
                isHoveredRef.current = true;
                const mesHovered = state.activePayload[0].payload.mes;
                onMonthHover?.(mesHovered);
              } else if (!state.isTooltipActive && isHoveredRef.current) {
                // Manejar el caso cuando el tooltip se desactiva pero el mouse aún está sobre el área del gráfico
                // Esto se puede ajustar si onMouseLeave ya cubre el caso deseado.
                // onMouseLeave?.(); // Podríamos llamar a onMouseLeave aquí también, pero lo manejamos en el div superior
              }
            }}
            // onClick={(state) => { /* Futura implementación para clic fijo */ }}
          >
            <CartesianGrid strokeDasharray="3 3" stroke="#F3F4F6" vertical={false} />
            <XAxis
              dataKey="mes_label"
              tick={{ fontSize: 10, fill: '#9CA3AF' }} 
              tickLine={false} 
              axisLine={{ stroke: '#E5E7EB' }}
              interval={2}
            />
            <YAxis
              domain={[0, 100]}
              tick={{ fontSize: 10, fill: '#9CA3AF' }}
              tickLine={false}
              axisLine={false}
              width={40}
              label={{ value: 'Nivel de riesgo %', angle: -90, position: 'insideLeft', style: { fontSize: 10, fill: '#9CA3AF' } }}
            />
            
            {/* Líneas de umbral */}
            <ReferenceLine y={50} stroke="#F59E0B" strokeDasharray="4 3" strokeWidth={1} label={{ value: 'Atención IEP', position: 'right', style: { fontSize: 9, fill: '#F59E0B' } }} />
            <ReferenceLine y={27.5} stroke="#EF4444" strokeDasharray="4 3" strokeWidth={1} label={{ value: 'Crítico IGR', position: 'right', style: { fontSize: 9, fill: '#EF4444' } }} />

            {/* Destacar el mes actual o seleccionado */}
            {currentMonth !== null && (
              <ReferenceLine
                x={`M${currentMonth}`}
                stroke="#38BDF8"
                strokeDasharray="2 2"
                label={{ value: 'Mes Seleccionado', position: 'top', style: { fontSize: 9, fill: '#38BDF8' } }}
              />
            )}
            {currentMonth === null && liveMonth !== 0 && (
              <ReferenceLine
                x={`M${liveMonth}`}
                stroke="#8B5CF6"
                strokeDasharray="2 2"
                label={{ value: 'Mes Actual (LIVE)', position: 'top', style: { fontSize: 9, fill: '#8B5CF6' } }}
              />
            )}

            {/* IGR como línea (tiene memoria) */}
            <Line
              type="monotone"
              dataKey="igr"
              stroke={isShowingSimulation ? '#A855F7' : COLOR_IGR_LINEA}
              strokeWidth={2.5}
              dot={false}
              name="Presión (IGR)"
              animationDuration={1000}
            />

            {/* IEP como puntos (transversal, sin memoria) */}
            <Scatter
              dataKey="iep"
              fill={isShowingSimulation ? '#C084FC' : COLOR_IEP_PUNTO}
              name="Exposición (IEP)"
              shape="circle"
              line={false}
            />

            <Tooltip content={<TooltipUnificado eventos={eventos} anticipacion={anticipacion} />} />
            <Legend
              iconType="circle"
              formatter={(v) => <span className="text-xs text-gray-600">{v}</span>}
            />
          </ComposedChart>
        </ResponsiveContainer>

        <p className="text-xs text-gray-400 mt-2 text-center">
          El IEP (puntos) anticipa el deterioro al IGR (línea) en aproximadamente 2 meses
        </p>
      </div>
    </div>
  )
}