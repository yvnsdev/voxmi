import { useState, useRef } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import api from '@/lib/api'
import { QK } from '@/constants/queryKeys'
import { useAuthStore } from '@/lib/store'
import { ESTADOS_MEDIDA } from '@/constants/lenguaje'
import {
  Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter
} from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue
} from '@/components/ui/select'
import { useToast } from '@/components/ui/use-toast'
import { AlertCircle } from 'lucide-react'

const LIMITE_MB = 1
const LIMITE_BYTES = LIMITE_MB * 1024 * 1024

export function ActualizarMedidaModal({ medida, onClose }) {
  const [nuevoEstado, setNuevoEstado] = useState(medida.estado)
  const [observacion, setObservacion] = useState('')
  const [plazo, setPlazo] = useState('corto')
  const [evidenciaBase64, setEvidenciaBase64] = useState(null)
  const [errorEvidencia, setErrorEvidencia] = useState(null)
  const fileRef = useRef(null)
  const queryClient = useQueryClient()
  const orgId = useAuthStore((s) => s.getOrgId())
  const { toast } = useToast()

  const handleArchivo = (e) => {
    const archivo = e.target.files[0]
    if (!archivo) return

    setErrorEvidencia(null)

    if (archivo.size > LIMITE_BYTES) {
      setErrorEvidencia(
        `El archivo supera el límite de ${LIMITE_MB}MB. ` +
        `Tamaño actual: ${(archivo.size / 1024 / 1024).toFixed(1)}MB. ` +
        `Comprima el documento antes de adjuntarlo.`
      )
      e.target.value = ''
      return
    }

    const reader = new FileReader()
    reader.onload = () => {
      const base64 = reader.result.split(',')[1]
      setEvidenciaBase64(base64)
    }
    reader.readAsDataURL(archivo)
  }

  const mutation = useMutation({
    mutationFn: () => api.put(`/gestion/medidas/${medida.id}/verificar`, {
      estado: nuevoEstado,
      observacion,
      evidencia: evidenciaBase64,
      plazo: evidenciaBase64 ? plazo : null,
    }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QK.MEDIDAS(orgId) })
      queryClient.invalidateQueries({ queryKey: QK.DIAGNOSTICO_ACCIONES(orgId) })
      toast({ title: 'Medida actualizada correctamente' })
      onClose()
    },
    onError: (err) => {
      toast({
        title: 'Error al actualizar',
        description: err.message,
        variant: 'destructive'
      })
    }
  })

  return (
    <Dialog open onOpenChange={onClose}>
      <DialogContent className="max-w-md">
        <DialogHeader>
          <DialogTitle className="text-sm font-semibold">Actualizar medida</DialogTitle>
        </DialogHeader>

        <div className="space-y-4 py-2">
          <div className="bg-gray-50 rounded-lg p-3">
            <p className="text-xs text-gray-500 mb-1">Medida</p>
            <p className="text-sm text-gray-900">{medida.descripcion}</p>
          </div>

          <div className="space-y-1.5">
            <Label className="text-xs">Estado actual</Label>
            <Select value={nuevoEstado} onValueChange={setNuevoEstado}>
              <SelectTrigger className="text-sm">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {Object.entries(ESTADOS_MEDIDA).map(([key, val]) => (
                  <SelectItem key={key} value={key} className="text-sm">
                    {val.etiqueta}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          <div className="space-y-1.5">
            <Label className="text-xs">Observación (opcional)</Label>
            <Textarea
              value={observacion}
              onChange={(e) => setObservacion(e.target.value)}
              placeholder="Describa brevemente el avance o situación..."
              className="text-sm resize-none h-20"
            />
          </div>

          <div className="space-y-1.5">
            <Label className="text-xs">Evidencia adjunta (máx. 1MB)</Label>

            <div className="flex items-center gap-2">
              <Select value={plazo} onValueChange={setPlazo}>
                <SelectTrigger className="w-36 text-sm">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="corto">Plazo corto</SelectItem>
                  <SelectItem value="mediano">Plazo mediano</SelectItem>
                  <SelectItem value="largo">Plazo largo</SelectItem>
                </SelectContent>
              </Select>

              <Button
                variant="outline"
                size="sm"
                onClick={() => fileRef.current?.click()}
                className="flex-1"
              >
                {evidenciaBase64 ? '✓ Archivo cargado' : 'Seleccionar archivo'}
              </Button>
            </div>

            <input
              ref={fileRef}
              type="file"
              accept=".pdf,.png,.jpg,.jpeg"
              className="hidden"
              onChange={handleArchivo}
            />

            {errorEvidencia && (
              <div className="flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-lg">
                <AlertCircle size={14} className="text-red-500 flex-shrink-0 mt-0.5" />
                <p className="text-xs text-red-700">{errorEvidencia}</p>
              </div>
            )}

            <p className="text-xs text-gray-400">
              Formatos aceptados: PDF, PNG, JPG · Máximo 1MB
            </p>
          </div>
        </div>

        <DialogFooter>
          <Button variant="outline" size="sm" onClick={onClose}>Cancelar</Button>
          <Button
            size="sm"
            onClick={() => mutation.mutate()}
            disabled={mutation.isPending}
            className="bg-voxmi-700 hover:bg-voxmi-600"
          >
            {mutation.isPending ? 'Guardando...' : 'Guardar cambios'}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}