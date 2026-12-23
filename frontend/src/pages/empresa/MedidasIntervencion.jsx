import { SeguimientoMedidas } from '@/components/normativo/SeguimientoMedidas'
import { DiagnosticoAccionesPanel } from '@/components/normativo/DiagnosticoAccionesPanel'
import { TopBar } from '@/components/shared/TopBar'

export default function MedidasIntervencion() {
  return (
    <div className="flex flex-col h-full">
      <TopBar titulo="Medidas de intervención" />
      <div className="p-6 space-y-6">
        <DiagnosticoAccionesPanel />
        <SeguimientoMedidas />
      </div>
    </div>
  )
}