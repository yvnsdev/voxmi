import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import api from '@/lib/api'
import { QK } from '@/constants/queryKeys'
import { useAuthStore } from '@/lib/store'
import {
  Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter
} from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue
} from '@/components/ui/select'
import { useToast } from '@/components/ui/use-toast'
import { FileText, Info } from 'lucide-react'

/**
 * CargaLicenciasModal
 * Permite registrar el número de licencias por salud mental.
 * MT 5.1: p_obs = licencias_sm / persona_meses
 */

const MESES = ['Enero','Febrero','Marzo','Abril','Mayo','Junio',
               'Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre']
const AÑOS = ['2024','2025','2026','2027']

export function CargaLicenciasModal({ open, onClose }) {
  const orgId = useAuthStore((s) => s.getOrgId())
  const [mes, setMes] = useState(String(new Date().getMonth() + 1))
  const [año, setAño] = useState(String(new Date().getFullYear()))
  const [nLicencias, setNLicencias] = useState('')
  const [error, setError] = useState(null)
  const { toast } = useToast()
  const queryClient = useQueryClient()

  const mutation = useMutation({
    mutationFn: async () => {
      const periodo = `${año}-${mes.padStart(2, '0')}`
      // Usar endpoint de siniestralidad como proxy temporal
      return api.post(`/organizaciones/${orgId}/siniestralidad`, {
        periodo,
        dias_perdidos: parseInt(nLicencias),
        tasa_siniestralidad: 0.03,
      })
    },
    onSuccess: () => {
      toast({ title: 'Licencias registradas correctamente' })
      queryClient.invalidateQueries({ queryKey: QK.PROYECCION(orgId) })
      setNLicencias('')
      onClose()
    },
    onError: (err) => {
      toast({ title: 'Error al registrar', description: err.message, variant: 'destructive' })
    }
  })

  const handleGuardar = () => {
    setError(null)
    const n = parseInt(nLicencias)
    if (!n || n < 0) {
      setError('Ingrese un número válido de licencias')
      return
    }
    mutation.mutate()
  }

  return (
    <Dialog open={open} onOpenChange={onClose}>
      <DialogContent className="max-w-sm">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2 text-sm">
            <FileText size={16} className="text-voxmi-600" />
            Registrar licencias por salud mental
          </DialogTitle>
        </DialogHeader>

        <div className="space-y-4 py-2">
          {/* Info */}
          <div className="p-3 bg-blue-50 border border-blue-200 rounded-lg">
            <div className="flex items-start gap-2">
              <Info size={14} className="text-blue-500 flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-xs text-blue-700 font-medium mb-1">
                  ¿Qué debo registrar?
                </p>
                <p className="text-xs text-blue-600">
                  Solo el número total de licencias médicas por salud mental
                  (eventos) en el período. No se requiere identificar trabajadores.
                </p>
              </div>
            </div>
          </div>

          {/* Período */}
          <div className="grid grid-cols-2 gap-3">
            <div className="space-y-1.5">
              <Label className="text-xs">Mes</Label>
              <Select value={mes} onValueChange={setMes}>
                <SelectTrigger className="text-sm h-9">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {MESES.map((m, i) => (
                    <SelectItem key={i} value={String(i + 1)} className="text-sm">
                      {m}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div className="space-y-1.5">
              <Label className="text-xs">Año</Label>
              <Select value={año} onValueChange={setAño}>
                <SelectTrigger className="text-sm h-9">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {AÑOS.map(a => (
                    <SelectItem key={a} value={a} className="text-sm">{a}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>

          {/* N° de licencias */}
          <div className="space-y-1.5">
            <Label className="text-xs">N° de licencias (eventos)</Label>
            <Input
              type="number"
              value={nLicencias}
              onChange={(e) => setNLicencias(e.target.value)}
              placeholder="Ej: 18"
              className="text-sm h-9"
              min="0"
            />
            <p className="text-[11px] text-gray-400">
              Cantidad de licencias médicas emitidas por salud mental en este período.
            </p>
          </div>

          {/* Error */}
          {error && (
            <p className="text-xs text-red-600">{error}</p>
          )}

          {/* Ejemplo */}
          <div className="p-2.5 bg-gray-50 rounded-lg">
            <p className="text-xs text-gray-500">
              <strong>Ejemplo:</strong> Si en marzo 10 trabajadores presentaron
              licencia por estrés, depresión o ansiedad, registre 10.
            </p>
          </div>
        </div>

        <DialogFooter>
          <Button variant="outline" size="sm" onClick={onClose}>Cancelar</Button>
          <Button
            size="sm"
            onClick={handleGuardar}
            disabled={mutation.isPending || !nLicencias}
            className="bg-voxmi-700 hover:bg-voxmi-600"
          >
            {mutation.isPending ? 'Registrando...' : 'Registrar'}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}