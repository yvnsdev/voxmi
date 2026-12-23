import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import api from '@/lib/api'
import { QK } from '@/constants/queryKeys'
import { useAuthStore } from '@/lib/store'
import {
  Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter
} from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { Label } from '@/components/ui/label'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue
} from '@/components/ui/select'
import { useToast } from '@/components/ui/use-toast'

export function RegistrarActaModal({ orgId, onClose }) {
  const [tipo, setTipo] = useState('ordinaria')
  const [temas, setTemas] = useState('')
  const [acuerdos, setAcuerdos] = useState('')
  const [asistentes, setAsistentes] = useState('')
  const queryClient = useQueryClient()
  const { toast } = useToast()

  const mutation = useMutation({
    mutationFn: () => api.post('/gestion/comite/acta', {
      organizacion_id: orgId,
      tipo,
      temas_tratados: temas,
      acuerdos,
      asistentes: asistentes.split(',').map(s => s.trim())
    }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: QK.COMITE_ESTADO(orgId) })
      toast({ title: 'Acta registrada correctamente' })
      onClose()
    },
    onError: () => {
      toast({
        title: 'Error al registrar el acta',
        variant: 'destructive'
      })
    }
  })

  return (
    <Dialog open onOpenChange={onClose}>
      <DialogContent className="max-w-md">
        <DialogHeader>
          <DialogTitle className="text-sm font-semibold">Registrar acta</DialogTitle>
        </DialogHeader>

        <div className="space-y-4 py-2">
          <div className="space-y-1.5">
            <Label className="text-xs">Tipo de acta</Label>
            <Select value={tipo} onValueChange={setTipo}>
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="ordinaria">Ordinaria</SelectItem>
                <SelectItem value="extraordinaria">Extraordinaria</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <div className="space-y-1.5">
            <Label className="text-xs">Temas tratados</Label>
            <Textarea
              value={temas}
              onChange={(e) => setTemas(e.target.value)}
              placeholder="Describa los temas tratados en la sesión..."
              className="text-sm resize-none h-24"
            />
          </div>

          <div className="space-y-1.5">
            <Label className="text-xs">Acuerdos alcanzados</Label>
            <Textarea
              value={acuerdos}
              onChange={(e) => setAcuerdos(e.target.value)}
              placeholder="Principales acuerdos..."
              className="text-sm resize-none h-20"
            />
          </div>

          <div className="space-y-1.5">
            <Label className="text-xs">Asistentes (separados por coma)</Label>
            <Input
              value={asistentes}
              onChange={(e) => setAsistentes(e.target.value)}
              placeholder="Nombre Apellido, Nombre Apellido"
              className="text-sm"
            />
          </div>
        </div>

        <DialogFooter>
          <Button variant="outline" size="sm" onClick={onClose}>Cancelar</Button>
          <Button
            size="sm"
            onClick={() => mutation.mutate()}
            disabled={!temas.trim() || !acuerdos.trim() || mutation.isPending}
            className="bg-voxmi-700 hover:bg-voxmi-600"
          >
            {mutation.isPending ? 'Registrando...' : 'Registrar acta'}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}