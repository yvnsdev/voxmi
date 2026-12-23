import { useAuthStore } from '@/lib/store'
import { TopBar } from '@/components/shared/TopBar'
import { CicloVigilanciaTimeline } from '@/components/normativo/CicloVigilanciaTimeline'
import { ResultadosCEALPanel } from '@/components/normativo/ResultadosCEALPanel'
import { DiagnosticoAccionesPanel } from '@/components/normativo/DiagnosticoAccionesPanel'
import { SeguimientoMedidas } from '@/components/normativo/SeguimientoMedidas'
import { EstadoComite } from '@/components/normativo/EstadoComite'
import { EstadoParcial } from '@/components/shared/EmptyState'
import { KPICard } from '@/components/shared/KPICard'
import { useNavigate } from 'react-router-dom'
import { RUTAS } from '@/constants/rutas'
import { PERFILES_EMPRESA } from '@/constants/lenguaje'
import { Button } from '@/components/ui/button'
import { FileText, Activity, Shield } from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { cumplimientoAPI } from '@/lib/api'
import { QK } from '@/constants/queryKeys'

/**
 * Dashboard principal de empresa.
 * 
 * Estructura de 5 secciones:
 * 1. Cumplimiento normativo (ciclo + CEAL + comité)
 * 2. Diagnóstico por unidad (disponible en pantalla de monitoreo)
 * 3. Proyección y aprendizaje (disponible en pantalla de monitoreo)
 * 4. Medidas y encuestas (diagnóstico-acciones + seguimiento)
 * 5. Reportabilidad (acceso desde topbar)
 */
export default function EmpresaDashboard() {
  const { perfilEmpresa, getOrgId, usuario } = useAuthStore()
  const orgId = getOrgId()
  const navigate = useNavigate()
  const perfil = perfilEmpresa?.perfil || 'D'
  const perfilConfig = PERFILES_EMPRESA[perfil]

  const { data: cumplimiento } = useQuery({
    queryKey: QK.CUMPLIMIENTO(orgId),
    queryFn: async () => {
      const res = await cumplimientoAPI.resumen(orgId)
      return res.data.data
    },
    enabled: !!orgId,
    staleTime: 5 * 60 * 1000,
  })

  return (
    <div className="flex flex-col h-full">
      <TopBar
        titulo="Inicio"
        subtitulo={`Proceso de vigilancia normativa — ${perfilConfig.label}`}
        acciones={
          <div className="flex items-center gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={() => navigate(RUTAS.EMPRESA_MONITOREO)}
            >
              <Activity size={14} className="mr-1.5" />
              Seguimiento y monitoreo
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={() => navigate(RUTAS.EMPRESA_EXPEDIENTE)}
            >
              <FileText size={14} className="mr-1.5" />
              Registro de cumplimiento
            </Button>
          </div>
        }
      />

      <div className="flex-1 overflow-auto p-6 space-y-6">

        {/* Banner de primer paso para perfiles D y C */}
        {perfilEmpresa?.primer_paso && (
          <EstadoParcial
            mensaje={`Próximo paso: ${perfilEmpresa.primer_paso}`}
          />
        )}

        {/* KPIs de cumplimiento */}
        {cumplimiento && (
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <KPICard
              label="Cumplimiento normativo"
              valor={`${cumplimiento.porcentaje_cumplimiento}%`}
              subtexto={`${cumplimiento.hitos_cumplidos} de ${cumplimiento.hitos_total} hitos`}
              color={
                cumplimiento.estado_general === 'CUMPLE' ? 'success' :
                cumplimiento.estado_general === 'INCUMPLE' ? 'danger' : 'warning'
              }
              onClick={() => navigate(RUTAS.EMPRESA_CUMPLIMIENTO)}
            />
            <KPICard
              label="Alertas legales"
              valor={cumplimiento.alertas_legales?.length || 0}
              subtexto="situaciones pendientes"
              color={cumplimiento.alertas_legales?.length > 0 ? 'danger' : 'neutral'}
              onClick={() => navigate(RUTAS.EMPRESA_CUMPLIMIENTO)}
            />
          </div>
        )}

        {/* SECCIÓN 1: Cumplimiento normativo */}
        <div className="border-t border-gray-200 pt-2">
          <p className="text-xs font-medium text-gray-400 uppercase tracking-wide mb-3">
            Cumplimiento normativo
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <CicloVigilanciaTimeline />
          <div className="space-y-6">
            <ResultadosCEALPanel />
            <EstadoComite />
          </div>
        </div>

        {/* SECCIÓN 2 y 3: Acceso desde Seguimiento y Monitoreo */}
        <div className="border-t border-gray-200 pt-2">
          <p className="text-xs font-medium text-gray-400 uppercase tracking-wide mb-3">
            Diagnóstico y proyección
          </p>
        </div>

        <div className="p-4 bg-cyan-50 border border-cyan-200 rounded-xl">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-cyan-800 font-medium">
                Diagnóstico por unidad y proyección del riesgo
              </p>
              <p className="text-xs text-cyan-700 mt-0.5">
                Disponible en la sección de Seguimiento y Monitoreo
              </p>
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={() => navigate(RUTAS.EMPRESA_MONITOREO)}
              className="border-cyan-300 text-cyan-700 hover:bg-cyan-100"
            >
              <Activity size={14} className="mr-1.5" />
              Ver seguimiento
            </Button>
          </div>
        </div>

        {/* SECCIÓN 4: Diagnóstico-acciones y medidas */}
        <div className="border-t border-gray-200 pt-2">
          <p className="text-xs font-medium text-gray-400 uppercase tracking-wide mb-3">
            Gestión: medidas y encuestas
          </p>
        </div>

        {(perfil === 'A' || perfil === 'B') && (
          <DiagnosticoAccionesPanel />
        )}

        {perfil === 'A' && (
          <SeguimientoMedidas />
        )}

        {/* SECCIÓN 5: Reportabilidad */}
        <div className="border-t border-gray-200 pt-2">
          <p className="text-xs font-medium text-gray-400 uppercase tracking-wide mb-3">
            Reportabilidad
          </p>
        </div>

        <div className="p-4 bg-gray-50 border border-gray-200 rounded-xl">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-800 font-medium flex items-center gap-2">
                <Shield size={14} className="text-voxmi-600" />
                Expediente de cumplimiento
              </p>
              <p className="text-xs text-gray-500 mt-0.5">
                Documentación descargable para fiscalización y defensa legal
              </p>
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={() => navigate(RUTAS.EMPRESA_EXPEDIENTE)}
            >
              <FileText size={14} className="mr-1.5" />
              Ver registro
            </Button>
          </div>
        </div>

      </div>
    </div>
  )
}