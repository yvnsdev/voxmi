import { useState, useRef } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { cealAPI } from '@/lib/api'
import { QK } from '@/constants/queryKeys'
import { useAuthStore } from '@/lib/store'
import {
  Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter
} from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { Label } from '@/components/ui/label'
import { Input } from '@/components/ui/input'
import { cn } from '@/lib/utils'
import { useToast } from '@/components/ui/use-toast'
import { Upload, FileText, AlertCircle, CheckCircle2 } from 'lucide-react'

/**
 * CargaCEALModal
 * 
 * Permite cargar el archivo Excel/CSV del CEAL-SM descargado de SUSESO.
 * 
 * Flujo:
 * 1. Seleccionar archivo
 * 2. Vista previa de dimensiones detectadas
 * 3. Confirmar carga
 * 4. El backend procesa y guarda en ceal_sm_aplicacion + ceal_sm_respuesta
 */

// Configuración de dimensiones CEAL-SM
const DIMENSIONES_CEAL = [
  { codigo: 'CT', nombre: 'Carga de trabajo', items: 3, rango: [0, 12] },
  { codigo: 'EM', nombre: 'Exigencias emocionales', items: 3, rango: [0, 12] },
  { codigo: 'DP', nombre: 'Desarrollo profesional', items: 3, rango: [0, 12] },
  { codigo: 'RC', nombre: 'Reconocimiento y claridad de rol', items: 8, rango: [0, 32] },
  { codigo: 'CR', nombre: 'Conflicto de rol', items: 3, rango: [0, 12] },
  { codigo: 'QL', nombre: 'Calidad del liderazgo', items: 4, rango: [0, 16] },
  { codigo: 'CM', nombre: 'Compañerismo', items: 4, rango: [0, 16] },
  { codigo: 'IT', nombre: 'Inseguridad en las condiciones de trabajo', items: 3, rango: [0, 12] },
  { codigo: 'TV', nombre: 'Equilibrio trabajo y vida privada', items: 3, rango: [0, 12] },
  { codigo: 'CJ', nombre: 'Confianza y justicia organizacional', items: 7, rango: [0, 28] },
  { codigo: 'VU', nombre: 'Vulnerabilidad', items: 6, rango: [6, 24] },
  { codigo: 'VA', nombre: 'Violencia y acoso', items: 7, rango: [0, 28] },
]

// Umbrales oficiales CEAL-SM para clasificación bajo/medio/alto
const UMBRALES_CEAL = {
  CT: { medio: 2, alto: 5 },
  EM: { medio: 2, alto: 6 },
  DP: { medio: 2, alto: 6 },
  RC: { medio: 5, alto: 10 },
  CR: { medio: 3, alto: 6 },
  QL: { medio: 3, alto: 8 },
  CM: { medio: 1, alto: 5 },
  IT: { medio: 3, alto: 6 },
  TV: { medio: 3, alto: 6 },
  CJ: { medio: 8, alto: 13 },
  VU: { medio: 7, alto: 12 },
  VA: { medio: 1, alto: 15 },
}

export function CargaCEALModal({ open, onClose }) {
  const orgId = useAuthStore((s) => s.getOrgId())
  const [archivo, setArchivo] = useState(null)
  const [preview, setPreview] = useState(null)
  const [error, setError] = useState(null)
  const [procesando, setProcesando] = useState(false)
  const fileRef = useRef(null)
  const { toast } = useToast()
  const queryClient = useQueryClient()

  // Procesar archivo seleccionado
  const handleArchivo = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return

    setArchivo(file)
    setError(null)
    setProcesando(true)

    try {
      // Leer archivo como texto
      const text = await file.text()
      const lineas = text.trim().split('\n')
      
      if (lineas.length < 2) {
        throw new Error('El archivo está vacío o no tiene datos suficientes.')
      }

      // Detectar delimitador (coma o tab)
      const delimitador = lineas[0].includes('\t') ? '\t' : ','
      
      // Parsear cabecera
      const cabecera = lineas[0].split(delimitador).map(h => h.trim().replace(/"/g, ''))
      
      // Parsear datos
      const datos = lineas.slice(1).map(linea => {
        const valores = linea.split(delimitador).map(v => v.trim().replace(/"/g, ''))
        const fila = {}
        cabecera.forEach((col, i) => {
          fila[col] = valores[i] || ''
        })
        return fila
      })

      // Detectar columnas de dimensiones
      const columnasDim = DIMENSIONES_CEAL.filter(dim => {
        return cabecera.some(col => col.toLowerCase().startsWith(dim.codigo.toLowerCase()))
      })

      if (columnasDim.length < 7) {
        throw new Error(`Solo se detectaron ${columnasDim.length} dimensiones. Se requieren al menos 7.`)
      }

      // Calcular resumen por dimensión
      const resumen = columnasDim.map(dim => {
        const colsDim = cabecera.filter(col => col.toLowerCase().startsWith(dim.codigo.toLowerCase()))
        let total = 0
        let count = 0
        
        datos.forEach(fila => {
          const puntaje = colsDim.reduce((sum, col) => sum + (parseFloat(fila[col]) || 0), 0)
          if (puntaje > 0 || colsDim.some(col => fila[col] === '0')) {
            total += puntaje
            count++
          }
        })

        const promedio = count > 0 ? total / count : 0
        const umbral = UMBRALES_CEAL[dim.codigo]
        let nivel = 'bajo'
        if (umbral && promedio >= umbral.alto) nivel = 'alto'
        else if (umbral && promedio >= umbral.medio) nivel = 'medio'

        return {
          ...dim,
          promedio: Math.round(promedio * 100) / 100,
          nivel,
          count
        }
      })

      setPreview({
        n_respuestas: datos.length,
        fecha: new Date().toISOString().split('T')[0],
        dimensiones: resumen,
        archivo_nombre: file.name
      })

    } catch (err) {
      setError(err.message)
      setPreview(null)
      setArchivo(null)
    } finally {
      setProcesando(false)
    }
  }

  // Enviar al backend
  const mutation = useMutation({
    mutationFn: async () => {
      const formData = new FormData()
      formData.append('archivo', archivo)
      formData.append('fecha_aplicacion', preview.fecha)
      return cealAPI.cargar(orgId, formData)
    },
    onSuccess: (res) => {
      toast({ title: 'CEAL-SM cargado correctamente' })
      queryClient.invalidateQueries({ queryKey: QK.CEAL_RESULTADOS(orgId) })
      queryClient.invalidateQueries({ queryKey: QK.PROYECCION(orgId) })
      onClose()
    },
    onError: (err) => {
      toast({ title: 'Error al cargar', description: err.message, variant: 'destructive' })
    }
  })

  const colorNivel = (nivel) => {
    if (nivel === 'alto') return 'text-red-700 bg-red-50 border-red-200'
    if (nivel === 'medio') return 'text-amber-700 bg-amber-50 border-amber-200'
    return 'text-green-700 bg-green-50 border-green-200'
  }

  return (
    <Dialog open={open} onOpenChange={onClose}>
      <DialogContent className="max-w-2xl">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2 text-sm">
            <Upload size={16} className="text-voxmi-600" />
            Cargar cuestionario CEAL-SM
          </DialogTitle>
        </DialogHeader>

        <div className="space-y-4 py-2">
          {/* Instrucciones */}
          <div className="p-3 bg-blue-50 border border-blue-200 rounded-lg">
            <div className="flex items-start gap-2">
              <FileText size={14} className="text-blue-500 flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-xs text-blue-700 font-medium mb-1">
                  Formato esperado
                </p>
                <p className="text-xs text-blue-600">
                  Archivo Excel (.xlsx) o CSV descargado de la plataforma SUSESO.
                  Debe contener las 12 dimensiones CEAL-SM con los puntajes por trabajador.
                </p>
              </div>
            </div>
          </div>

          {/* Selector de archivo */}
          {!preview && (
            <div className="space-y-2">
              <Label className="text-xs">Archivo CEAL-SM</Label>
              <div
                className="border-2 border-dashed border-gray-300 rounded-xl p-8 text-center hover:border-voxmi-400 transition-colors cursor-pointer"
                onClick={() => fileRef.current?.click()}
              >
                <Upload size={32} className="text-gray-400 mx-auto mb-3" />
                <p className="text-sm text-gray-600 mb-1">
                  {archivo ? archivo.name : 'Arrastra el archivo o haz clic para seleccionar'}
                </p>
                <p className="text-xs text-gray-400">
                  Formatos aceptados: .xlsx, .csv
                </p>
              </div>
              <input
                ref={fileRef}
                type="file"
                accept=".xlsx,.csv,.txt"
                className="hidden"
                onChange={handleArchivo}
              />
            </div>
          )}

          {/* Procesando */}
          {procesando && (
            <div className="text-center py-4">
              <div className="w-8 h-8 border-2 border-voxmi-600 border-t-transparent rounded-full animate-spin mx-auto mb-2" />
              <p className="text-sm text-gray-500">Procesando archivo...</p>
            </div>
          )}

          {/* Error */}
          {error && (
            <div className="flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-lg">
              <AlertCircle size={14} className="text-red-500 flex-shrink-0 mt-0.5" />
              <p className="text-xs text-red-700">{error}</p>
            </div>
          )}

          {/* Vista previa */}
          {preview && (
            <div className="space-y-3">
              <div className="flex items-center gap-2 text-sm">
                <CheckCircle2 size={16} className="text-green-500" />
                <span className="text-gray-900 font-medium">
                  {preview.n_respuestas} respuestas detectadas
                </span>
                <span className="text-xs text-gray-400">
                  · {preview.archivo_nombre}
                </span>
              </div>

              {/* Fecha de aplicación */}
              <div className="space-y-1.5">
                <Label className="text-xs">Fecha de aplicación</Label>
                <Input
                  type="date"
                  value={preview.fecha}
                  onChange={(e) => setPreview({ ...preview, fecha: e.target.value })}
                  className="text-sm"
                />
              </div>

              {/* Tabla de dimensiones */}
              <div className="border border-gray-200 rounded-lg overflow-hidden">
                <div className="grid grid-cols-12 gap-2 px-4 py-2 bg-gray-50 text-xs font-medium text-gray-500 uppercase">
                  <div className="col-span-5">Dimensión</div>
                  <div className="col-span-3 text-center">Promedio</div>
                  <div className="col-span-4 text-center">Clasificación</div>
                </div>
                <div className="divide-y divide-gray-100 max-h-60 overflow-y-auto">
                  {preview.dimensiones.map((dim) => (
                    <div key={dim.codigo} className="grid grid-cols-12 gap-2 px-4 py-2.5 items-center">
                      <div className="col-span-5">
                        <p className="text-xs text-gray-700">{dim.nombre}</p>
                        <p className="text-[10px] text-gray-400">{dim.items} ítems</p>
                      </div>
                      <div className="col-span-3 text-center">
                        <span className="text-xs font-medium text-gray-900">
                          {dim.promedio}
                        </span>
                      </div>
                      <div className="col-span-4 text-center">
                        <span className={cn(
                          'text-xs px-2 py-0.5 rounded-full border font-medium',
                          colorNivel(dim.nivel)
                        )}>
                          {dim.nivel === 'alto' ? 'Riesgo alto' :
                           dim.nivel === 'medio' ? 'Riesgo medio' : 'Riesgo bajo'}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Nota de umbrales */}
              <p className="text-xs text-gray-400">
                Clasificación según umbrales oficiales CEAL-SM/SUSESO (Manual 2023).
                Los puntajes se calculan como suma de ítems por dimensión.
              </p>
            </div>
          )}
        </div>

        <DialogFooter>
          <Button variant="outline" size="sm" onClick={onClose}>
            Cancelar
          </Button>
          <Button
            size="sm"
            onClick={() => mutation.mutate()}
            disabled={!preview || mutation.isPending}
            className="bg-voxmi-700 hover:bg-voxmi-600"
          >
            {mutation.isPending ? 'Cargando...' : 'Confirmar carga'}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}