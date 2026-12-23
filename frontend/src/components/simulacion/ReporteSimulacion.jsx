// frontend/src/components/simulacion/ReporteSimulacion.jsx

import { useState } from 'react'
import { FileText, Download, Share2, TrendingUp, TrendingDown, Calendar, AlertCircle } from 'lucide-react'
import { cn } from '@/lib/utils'

export default function ReporteSimulacion({ 
  escenario, 
  impacto, 
  centroAfectado,
  ventanaAnticipacion,
  iepBase,
  iepFinal,
  factoresAplicados
}) {
  const [isOpen, setIsOpen] = useState(false)

  if (!escenario) {
    return null
  }

  const handleExportPDF = () => {
    // En producción, llamar a API de generación de PDF
    console.log('Exportar reporte:', {
      escenario,
      impacto,
      centroAfectado,
      ventanaAnticipacion
    })
    alert('Funcionalidad de exportación disponible en versión completa')
  }

  const handleShare = () => {
    // En producción, copiar enlace al portapapeles
    const url = window.location.href
    navigator.clipboard.writeText(url)
    alert('Enlace copiado al portapapeles')
  }

  const tendencia = impacto > 0 ? 'deterioro' : 'mejora'
  const tendenciaColor = tendencia === 'deterioro' ? 'text-red-600' : 'text-green-600'
  const TendenciaIcon = tendencia === 'deterioro' ? TrendingUp : TrendingDown

  return (
    <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full px-4 py-3 flex items-center justify-between hover:bg-gray-50 transition-colors"
      >
        <div className="flex items-center gap-2">
          <FileText size={16} className="text-gray-500" />
          <span className="text-sm font-semibold text-gray-900">Reporte de simulación</span>
          {escenario && (
            <span className="text-xs px-2 py-0.5 rounded-full bg-cyan-100 text-cyan-700">
              Escenario activo
            </span>
          )}
        </div>
        <div className="flex items-center gap-2">
          <button 
            onClick={(e) => { e.stopPropagation(); handleExportPDF() }}
            className="p-1 hover:bg-gray-100 rounded"
            title="Exportar PDF"
          >
            <Download size={14} className="text-gray-400" />
          </button>
          <button 
            onClick={(e) => { e.stopPropagation(); handleShare() }}
            className="p-1 hover:bg-gray-100 rounded"
            title="Compartir"
          >
            <Share2 size={14} className="text-gray-400" />
          </button>
          <span className="text-gray-400 text-sm">{isOpen ? '▲' : '▼'}</span>
        </div>
      </button>
      
      {isOpen && (
        <div className="px-4 pb-4 space-y-3 border-t border-gray-100 pt-3">
          {/* Resumen del escenario */}
          <div className="bg-gray-50 rounded-lg p-3">
            <p className="text-xs text-gray-500 mb-1">Escenario aplicado</p>
            <p className="text-sm text-gray-800">
              {factoresAplicados?.directos && Object.keys(factoresAplicados.directos).length > 0 && (
                <span>Aumento de {Object.keys(factoresAplicados.directos).join(', ')}</span>
              )}
              {factoresAplicados?.inversos && Object.keys(factoresAplicados.inversos).length > 0 && (
                <span className="ml-1">
                  {Object.keys(factoresAplicados.inversos).length > 0 && 'Mejora de '}
                  {Object.keys(factoresAplicados.inversos).join(', ')}
                </span>
              )}
              {(!factoresAplicados?.directos || Object.keys(factoresAplicados.directos).length === 0) &&
               (!factoresAplicados?.inversos || Object.keys(factoresAplicados.inversos).length === 0) && (
                <span>Simulación base (sin factores)</span>
              )}
            </p>
          </div>
          
          {/* Impacto en IEP */}
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-gray-500">IEP Global</p>
              <div className="flex items-baseline gap-2">
                <span className="text-lg font-semibold text-gray-700">{iepBase?.toFixed(2)}</span>
                <TendenciaIcon size={14} className={tendenciaColor} />
                <span className={cn('text-sm font-medium', tendenciaColor)}>
                  {Math.abs(impacto).toFixed(1)}%
                </span>
                <span className="text-sm text-gray-500">→ {iepFinal?.toFixed(2)}</span>
              </div>
            </div>
            <div className="text-right">
              <p className="text-xs text-gray-500">Ventana de anticipación</p>
              <div className="flex items-center gap-1">
                <Calendar size={12} className="text-cyan-500" />
                <span className="text-sm font-semibold text-gray-800">
                  {ventanaAnticipacion || 'N/A'} meses
                </span>
              </div>
            </div>
          </div>
          
          {/* Centro crítico */}
          {centroAfectado && (
            <div className="flex items-center gap-2">
              <AlertCircle size={12} className="text-amber-500" />
              <span className="text-xs text-gray-600">
                Centro más afectado: <span className="font-medium">{centroAfectado}</span>
              </span>
            </div>
          )}
          
          {/* Recomendación */}
          <div className={cn(
            'p-3 rounded-lg text-xs',
            tendencia === 'deterioro' ? 'bg-red-50 text-red-700' : 'bg-green-50 text-green-700'
          )}>
            {tendencia === 'deterioro' ? (
              <>
                <p className="font-medium mb-1">⚠️ Riesgo en aumento</p>
                <p>Se recomienda implementar medidas correctivas focalizadas en los centros críticos.</p>
              </>
            ) : (
              <>
                <p className="font-medium mb-1">✅ Trayectoria favorable</p>
                <p>Las medidas aplicadas muestran impacto positivo. Mantener monitoreo continuo.</p>
              </>
            )}
          </div>
          
          {/* Footer */}
          <p className="text-[10px] text-gray-400 text-center">
            Simulación basada en datos reales de la organización
          </p>
        </div>
      )}
    </div>
  )
}