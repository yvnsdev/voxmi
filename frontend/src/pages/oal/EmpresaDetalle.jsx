import { useParams, useNavigate } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { RUTAS } from '@/constants/rutas'
import { TopBar } from '@/components/shared/TopBar'
import { useEffect, useState } from 'react'
import { useAuthStore } from '@/lib/store'
import api from '@/lib/api'

import { CicloVigilanciaTimeline } from '@/components/normativo/CicloVigilanciaTimeline'
import { ResultadosCEALPanel } from '@/components/normativo/ResultadosCEALPanel'
import { DiagnosticoAccionesPanel } from '@/components/normativo/DiagnosticoAccionesPanel'
import { SeguimientoMedidas } from '@/components/normativo/SeguimientoMedidas'
import { EstadoComite } from '@/components/normativo/EstadoComite'
import { PrescribirModal } from '@/components/oal/PrescribirModal'

export default function EmpresaDetalle() {
  const { orgId } = useParams()
  const navigate = useNavigate()
  const [modalPrescribir, setModalPrescribir] = useState(false)
  const [empresaNombre, setEmpresaNombre] = useState('')

  // Cargar nombre de la empresa
  const cargarEmpresa = async () => {
    try {
      const res = await api.get(`/organizaciones/${orgId}`)
      setEmpresaNombre(res.data.data.razon_social)
    } catch (err) {
      console.error('Error cargando empresa:', err)
    }
  }

  useEffect(() => {
    if (orgId) cargarEmpresa()
  }, [orgId])

  return (
    <div className="flex flex-col h-full">
      <TopBar
        titulo="Detalle de empresa"
        subtitulo="Vista completa del estado normativo"
        acciones={
          <Button
            onClick={() => setModalPrescribir(true)}
            className="bg-voxmi-600 hover:bg-voxmi-700"
          >
            Prescribir medida
          </Button>
        }
      >
        <Button
          variant="ghost"
          size="sm"
          onClick={() => navigate(RUTAS.OAL_DASHBOARD)}
          className="mr-2"
        >
          <ArrowLeft className="h-4 w-4 mr-1" />
          Volver
        </Button>
      </TopBar>

      <div className="flex-1 overflow-auto p-6 space-y-6">
        {/* Diagnóstico CEAL-SM */}
        {orgId && <ResultadosCEALPanel orgId={orgId} modoOAL={true} />}

        {/* Ciclo de Vigilancia */}
        <CicloVigilanciaTimeline orgId={orgId} />

        {/* Diagnóstico y Acciones */}
        <DiagnosticoAccionesPanel orgId={orgId} modoOAL={true} />

        {/* Seguimiento de Medidas */}
        <SeguimientoMedidas orgId={orgId} modoOAL={true} />

        {/* Estado del Comité */}
        <EstadoComite orgId={orgId} />
      </div>

      {/* Modal de prescripción */}
      <PrescribirModal
        isOpen={modalPrescribir}
        onClose={() => setModalPrescribir(false)}
        empresaId={orgId}
        empresaNombre={empresaNombre}
        onSuccess={() => {
          setModalPrescribir(false)
          // Recargar datos si es necesario
        }}
      />
    </div>
  )
}
