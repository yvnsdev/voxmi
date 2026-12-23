import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '@/lib/api'
import { QK } from '@/constants/queryKeys'
import { useAuthStore } from '@/lib/store'
import { TopBar } from '@/components/shared/TopBar'
import { Skeleton } from '@/components/ui/skeleton'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue
} from '@/components/ui/select'
import { cn } from '@/lib/utils'
import { TIPOS_OBSERVACION } from '@/constants/lenguaje'
import { Shield, AlertTriangle, MessageSquare } from 'lucide-react'
import { useState } from 'react'
import { useToast } from '@/components/ui/use-toast'

export default function DashboardComite() {
  const orgId = useAuthStore((s) => s.getOrgId())
  const { toast } = useToast()
  const queryClient = useQueryClient()

  const [tipoObs, setTipoObs] = useState('observacion')
  const [textoObs, setTextoObs] = useState('')
  const [medidaSeleccionada, setMedidaSeleccionada] = useState('')

  const { data, isLoading } = useQuery({
    queryKey: QK.COMITE_DASHBOARD(orgId),
    queryFn: async () => {
      const res = await api.get(`/comite/dashboard/${orgId}`)
      return res.data.data
    },
    enabled: !!orgId,
    staleTime: 5 * 60 * 1000,
  })

  const mutObservacion = useMutation({
    mutationFn: () => api.post(`/gestion/medidas/${medidaSeleccionada}/observacion`, {
      tipo: tipoObs,
      texto: textoObs,
    }),
    onSuccess: () => {
      setTextoObs('')
      setMedidaSeleccionada('')
      queryClient.invalidateQueries({ queryKey: QK.COMITE_DASHBOARD(orgId) })
      toast({ title: 'Tu comentario fue registrado correctamente.' })
    },
    onError: () => {
      toast({
        title: 'No se pudo registrar el comentario.',
        variant: 'destructive'
      })
    }
  })

  if (isLoading) {
    return (
      <div className="flex flex-col h-full">
        <TopBar titulo="Panel del Comité" />
        <div className="p-6 space-y-4">
          <Skeleton className="h-24 w-full rounded-xl" />
          <Skeleton className="h-48 w-full rounded-xl" />
        </div>
      </div>
    )
  }

  const compromisos = data?.compromisos || []
  const dimensiones = data?.dimensiones_a_atender || []
  const factores = data?.factores_positivos || []

  const colorEstadoCompromiso = {
    'En ejecución':      'bg-amber-100 text-amber-700',
    'Pendiente de inicio': 'bg-blue-50 text-blue-700',
    'Verificada':        'bg-green-100 text-green-700',
    'Vencida sin verificar': 'bg-red-100 text-red-700',
    'Cerrada':           'bg-gray-100 text-gray-600',
  }

  return (
    <div className="flex flex-col h-full">
      <TopBar
        titulo="Panel del Comité de Aplicación"
        subtitulo={data?.organizacion_nombre}
      />

      <div className="flex-1 overflow-auto p-6 space-y-6">

        <div className={cn(
          'rounded-xl border p-6',
          data?.estado_simple?.includes('alto')
            ? 'bg-red-50 border-red-200'
            : data?.estado_simple?.includes('moderado')
            ? 'bg-amber-50 border-amber-200'
            : 'bg-green-50 border-green-200'
        )}>
          <p className="text-base font-semibold text-gray-900 leading-relaxed">
            {data?.estado_simple || 'Cargando estado...'}
          </p>

          {data?.señal_seguimiento && (
            <p className="text-sm text-gray-600 mt-2">
              {data.señal_seguimiento}
            </p>
          )}
        </div>

        {dimensiones.length > 0 && (
          <div className="bg-white rounded-xl border border-gray-200">
            <div className="px-5 py-4 border-b border-gray-100">
              <h2 className="text-sm font-semibold text-gray-900 flex items-center gap-2">
                <AlertTriangle size={15} className="text-amber-500" />
                Áreas que necesitan atención
              </h2>
            </div>
            <div className="p-5 space-y-3">
              {dimensiones.map((d, i) => (
                <div
                  key={i}
                  className="flex items-start gap-3 p-3 bg-amber-50 rounded-lg border border-amber-200"
                >
                  <AlertTriangle size={14} className="text-amber-500" />
                  <div>
                    <p className="text-sm font-medium text-gray-900">{d.nombre}</p>
                    <p className="text-xs text-gray-600 mt-0.5">{d.mensaje}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {factores.length > 0 && (
          <div className="bg-white rounded-xl border border-gray-200">
            <div className="px-5 py-4 border-b border-gray-100">
              <h2 className="text-sm font-semibold text-gray-900 flex items-center gap-2">
                <Shield size={15} className="text-green-500" />
                Lo que está funcionando well
              </h2>
            </div>
            <div className="p-5 space-y-3">
              {factores.map((f, i) => (
                <div
                  key={i}
                  className="flex items-start gap-3 p-3 bg-green-50 rounded-lg border border-green-200"
                >
                  <Shield size={14} className="text-green-500" />
                  <div>
                    <p className="text-sm font-medium text-gray-900">{f.nombre}</p>
                    <p className="text-xs text-gray-600 mt-0.5">{f.mensaje}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {compromisos.length > 0 && (
          <div className="bg-white rounded-xl border border-gray-200">
            <div className="px-5 py-4 border-b border-gray-100">
              <h2 className="text-sm font-semibold text-gray-900">
                Compromisos de la empresa
              </h2>
              <p className="text-xs text-gray-400 mt-0.5">
                Medidas que la empresa se comprometió a implementar
              </p>
            </div>
            <div className="divide-y divide-gray-100">
              {compromisos.map((c, i) => (
                <div key={i} className="px-5 py-4 flex items-start gap-4">
                  <div className="flex-1">
                    <p className="text-sm text-gray-900">{c.descripcion}</p>
                    <p className="text-xs text-gray-500 mt-1">{c.plazo_texto}</p>
                  </div>
                  <span className={cn(
                    'text-xs px-2 py-0.5 rounded-full font-medium',
                    colorEstadoCompromiso[c.estado] || 'bg-gray-100 text-gray-600'
                  )}>
                    {c.estado}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        <div className="bg-white rounded-xl border border-gray-200">
          <div className="px-5 py-4 border-b border-gray-100">
            <h2 className="text-sm font-semibold text-gray-900 flex items-center gap-2">
              <MessageSquare size={15} className="text-voxmi-600" />
              ¿Tienes algo que comentar?
            </h2>
            <p className="text-xs text-gray-400 mt-0.5">
              Puedes registrar consultas, observaciones o solicitar una reunión.
            </p>
          </div>

          <div className="p-5 space-y-4">
            {compromisos.length > 0 && (
              <div className="space-y-1.5">
                <p className="text-xs font-medium text-gray-700">
                  Compromiso relacionado (opcional)
                </p>
                <Select
                  value={medidaSeleccionada}
                  onValueChange={setMedidaSeleccionada}
                >
                  <SelectTrigger className="text-sm">
                    <SelectValue placeholder="Seleccionar compromiso..." />
                  </SelectTrigger>
                  <SelectContent>
                    {compromisos.map((c, i) => (
                      <SelectItem key={i} value={c.id || String(i)} className="text-sm">
                        <span className="truncate">{c.descripcion}</span>
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            )}

            <div className="space-y-1.5">
              <p className="text-xs font-medium text-gray-700">Tipo de comentario</p>
              <div className="flex gap-2">
                {Object.entries(TIPOS_OBSERVACION).map(([key, label]) => (
                  <button
                    key={key}
                    onClick={() => setTipoObs(key)}
                    className={cn(
                      'flex-1 py-2 text-xs rounded-lg border transition-colors',
                      tipoObs === key
                        ? 'bg-voxmi-700 text-white border-voxmi-700'
                        : 'text-gray-600 border-gray-200 hover:border-gray-300'
                    )}
                  >
                    {label}
                  </button>
                ))}
              </div>
            </div>

            <div className="space-y-1.5">
              <p className="text-xs font-medium text-gray-700">Tu comentario</p>
              <Textarea
                value={textoObs}
                onChange={(e) => setTextoObs(e.target.value)}
                placeholder="Escribe tu comentario aquí..."
                className="text-sm resize-none h-24"
              />
            </div>

            <Button
              onClick={() => mutObservacion.mutate()}
              disabled={!textoObs.trim() || mutObservacion.isPending}
              className="w-full bg-voxmi-700 hover:bg-voxmi-600"
              size="sm"
            >
              {mutObservacion.isPending ? 'Enviando...' : 'Registrar comentario'}
            </Button>
          </div>
        </div>
      </div>
    </div>
  )
}