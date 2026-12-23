import { useState } from 'react'
import { pdf } from '@react-pdf/renderer'
import { ExpedienteDocument } from './ExpedienteDocument'
import {
  Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter
} from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { Checkbox } from '@/components/ui/checkbox'
import { Label } from '@/components/ui/label'
import { useAuthStore } from '@/lib/store'
import { cumplimientoAPI } from '@/lib/api'
import { formatFechaCorta } from '@/lib/utils'
import { Download, Shield } from 'lucide-react'
import { useToast } from '@/components/ui/use-toast'

const SECCIONES = [
  { key: 'ceal',       label: 'Diagnóstico CEAL-SM',     default: true },
  { key: 'comite',     label: 'Comité de Aplicación',    default: true },
  { key: 'medidas',    label: 'Medidas de intervención', default: true },
  { key: 'grupos',     label: 'Análisis participativo',  default: true },
  { key: 'hitos',      label: 'Hitos normativos',        default: true },
  { key: 'seguimiento',label: 'Encuestas de seguimiento (anexo)', default: false },
]

export function GeneradorExpedientePDF({ orgId, expedienteData, onClose }) {
  const { usuario } = useAuthStore()
  const { toast } = useToast()
  const [seccionesActivas, setSeccionesActivas] = useState(
    Object.fromEntries(SECCIONES.map(s => [s.key, s.default]))
  )
  const [generando, setGenerando] = useState(false)

  const toggleSeccion = (key) => {
    setSeccionesActivas(prev => ({ ...prev, [key]: !prev[key] }))
  }

  const handleGenerar = async () => {
    setGenerando(true)
    try {
      let datos = expedienteData
      if (seccionesActivas.seguimiento && !datos?.anexo_seguimiento) {
        const res = await cumplimientoAPI.expediente(orgId, { incluir_seguimiento: true })
        datos = res.data.data
      }

      const blob = await pdf(
        <ExpedienteDocument
          datos={datos}
          secciones={seccionesActivas}
          usuario={usuario}
        />
      ).toBlob()

      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      const fecha = new Date().toISOString().split('T')[0]
      link.download = `expediente-voxmi-${fecha}.pdf`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      URL.revokeObjectURL(url)

      toast({
        title: 'Expediente generado correctamente',
        description: `Hash de integridad: ${datos?.hash_integridad?.substring(0, 16)}...`
      })
      onClose()
    } catch (error) {
      toast({
        title: 'Error al generar el expediente',
        description: 'Intente nuevamente o contacte al soporte técnico.',
        variant: 'destructive'
      })
    } finally {
      setGenerando(false)
    }
  }

  return (
    <Dialog open onOpenChange={onClose}>
      <DialogContent className="max-w-md">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2 text-sm">
            <Shield size={16} className="text-voxmi-600" />
            Generar expediente de cumplimiento
          </DialogTitle>
        </DialogHeader>

        <div className="space-y-4 py-2">
          <p className="text-xs text-gray-500">
            El expediente incluye toda la actividad normativa registrada en VoxMi
            para esta organización. Se generará un PDF con firma de integridad.
          </p>

          {expedienteData && (
            <div className="bg-gray-50 rounded-lg p-3 text-xs text-gray-500">
              <p className="font-medium text-gray-700 mb-1">{expedienteData.organizacion?.razon_social}</p>
              <p>{expedienteData.linea_tiempo?.length || 0} eventos registrados</p>
              <p>Generado por: {expedienteData.usuario_generador || usuario?.email}</p>
            </div>
          )}

          <div className="space-y-3">
            <p className="text-xs font-medium text-gray-700">Secciones a incluir:</p>
            {SECCIONES.map((seccion) => (
              <div key={seccion.key} className="flex items-center gap-3">
                <Checkbox
                  id={seccion.key}
                  checked={seccionesActivas[seccion.key]}
                  onCheckedChange={() => toggleSeccion(seccion.key)}
                />
                <Label htmlFor={seccion.key} className="text-sm text-gray-700 cursor-pointer">
                  {seccion.label}
                  {seccion.key === 'seguimiento' && (
                    <span className="text-xs text-cyan-600 ml-1">(evidencia complementaria)</span>
                  )}
                </Label>
              </div>
            ))}
          </div>

          <div className="flex items-start gap-2 p-3 bg-blue-50 border border-blue-200 rounded-lg">
            <Shield size={13} className="text-blue-500 flex-shrink-0 mt-0.5" />
            <p className="text-xs text-blue-700">
              El expediente incluye un hash de integridad SHA-256 que permite
              verificar que el documento no ha sido modificado.
            </p>
          </div>
        </div>

        <DialogFooter>
          <Button variant="outline" size="sm" onClick={onClose}>Cancelar</Button>
          <Button
            size="sm"
            onClick={handleGenerar}
            disabled={generando}
            className="bg-voxmi-700 hover:bg-voxmi-600"
          >
            <Download size={13} className="mr-1.5" />
            {generando ? 'Generando PDF...' : 'Generar y descargar'}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}