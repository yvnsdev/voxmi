import { ResultadosCEALPanel } from '@/components/normativo/ResultadosCEALPanel'
import { TopBar } from '@/components/shared/TopBar'

export default function ResultadosCEAL() {
  return (
    <div className="flex flex-col h-full">
      <TopBar titulo="Resultados del diagnóstico" />
      <div className="p-6">
        <ResultadosCEALPanel />
      </div>
    </div>
  )
}