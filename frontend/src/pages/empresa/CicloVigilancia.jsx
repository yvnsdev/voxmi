import { CicloVigilanciaTimeline } from '@/components/normativo/CicloVigilanciaTimeline'
import { TopBar } from '@/components/shared/TopBar'

export default function CicloVigilancia() {
  return (
    <div className="flex flex-col h-full">
      <TopBar titulo="Proceso de vigilancia" />
      <div className="p-6">
        <CicloVigilanciaTimeline />
      </div>
    </div>
  )
}