import { EstadoComite } from '@/components/normativo/EstadoComite'
import { TopBar } from '@/components/shared/TopBar'

export default function Comite() {
  return (
    <div className="flex flex-col h-full">
      <TopBar titulo="Comité de Aplicación" />
      <div className="p-6">
        <EstadoComite />
      </div>
    </div>
  )
}