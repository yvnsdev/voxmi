import { useState, useEffect } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { api, centrosCostoAPI } from '@/lib/api' // Importar centrosCostoAPI
import { QK } from '@/constants/queryKeys'
import { useAuthStore } from '@/lib/store'
import { Skeleton } from '@/components/ui/skeleton'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue
} from '@/components/ui/select'
import { cn } from '@/lib/utils'
import { useToast } from '@/components/ui/use-toast'
import { Plus, Pencil, Trash2, Building2, AlertCircle } from 'lucide-react'

/* ==========================================================================
   CentrosCostoEditor
   Permite administrar los centros de costo de la organización.
   - Agregar, editar, eliminar centros
   - Validación de dotación total
   - Perfiles de puesto con carga base predefinida
   ========================================================================== */

const PERFILES = [
  { id: 'oficina', nombre: 'Oficina', carga: 0.45 },
  { id: 'terreno', nombre: 'Terreno', carga: 0.70 },
  { id: 'comercial', nombre: 'Comercial', carga: 0.65 },
  { id: 'callcenter', nombre: 'Call Center', carga: 0.75 },
  { id: 'bodega', nombre: 'Bodega', carga: 0.55 },
  { id: 'tecnico', nombre: 'Técnico', carga: 0.50 },
  { id: 'atencion', nombre: 'Atención a público', carga: 0.58 },
]

export function CentrosCostoEditor() {
  const orgId = useAuthStore((s) => s.getOrgId())
  const [editando, setEditando] = useState(null)
  const [nuevoNombre, setNuevoNombre] = useState('')
  const [nuevaDotacion, setNuevaDotacion] = useState('')
  const [nuevoPerfil, setNuevoPerfil] = useState('oficina')
  const [mostrarForm, setMostrarForm] = useState(false)
  const [error, setError] = useState(null)
  const { toast } = useToast()
  const queryClient = useQueryClient()

  // Obtener organización (dotación total)
  const { data: org } = useQuery({
    queryKey: [QK.ORGANIZACION, orgId],
    queryFn: async () => {
      const res = await api.get(`/organizaciones/${orgId}`)
      return res.data.data
    },
    enabled: !!orgId,
  })

  // Obtener centros existentes
  const { data: centros = [], isLoading } = useQuery({
    queryKey: [QK.CENTROS_COSTO, orgId],
    queryFn: async () => {
      const res = await centrosCostoAPI.listar(orgId)
      return res.data.data
    },
    enabled: !!orgId,
  })

  const dotacionTotal = org?.dotacion_referencia || 0
  const dotacionAsignada = centros.reduce((sum, c) => sum + (c.dotacion || 0), 0)
  const dotacionDisponible = dotacionTotal - dotacionAsignada

  // Mutations para CRUD de centros de costo
  const createCentroMutation = useMutation({
    mutationFn: (newCentro) => centrosCostoAPI.crear(newCentro),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QK.CENTROS_COSTO, orgId] })
      queryClient.invalidateQueries({ queryKey: [QK.ORGANIZACION, orgId] }) // Para actualizar dotación total
      toast({ title: 'Centro agregado correctamente.' })
      handleCancelar()
    },
    onError: (err) => {
      setError(err.response?.data?.detail || 'Error al agregar centro.')
      toast({ title: 'Error', description: 'No se pudo agregar el centro.', variant: 'destructive' })
    },
  })

  const updateCentroMutation = useMutation({
    mutationFn: ({ id, updatedCentro }) => centrosCostoAPI.actualizar(id, updatedCentro),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QK.CENTROS_COSTO, orgId] })
      queryClient.invalidateQueries({ queryKey: [QK.ORGANIZACION, orgId] })
      toast({ title: 'Centro actualizado correctamente.' })
      handleCancelar()
    },
    onError: (err) => {
      setError(err.response?.data?.detail || 'Error al actualizar centro.')
      toast({ title: 'Error', description: 'No se pudo actualizar el centro.', variant: 'destructive' })
    },
  })

  const deleteCentroMutation = useMutation({
    mutationFn: (id) => centrosCostoAPI.eliminar(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QK.CENTROS_COSTO, orgId] })
      queryClient.invalidateQueries({ queryKey: [QK.ORGANIZACION, orgId] })
      toast({ title: 'Centro eliminado correctamente.' })
    },
    onError: (err) => {
      setError(err.response?.data?.detail || 'Error al eliminar centro.')
      toast({ title: 'Error', description: 'No se pudo eliminar el centro.', variant: 'destructive' })
    },
  })

  // Validar formulario
  const validarForm = () => {
    setError(null)
    if (!nuevoNombre.trim()) {
      setError('El nombre es obligatorio')
      return false
    }
    const dot = parseInt(nuevaDotacion)
    if (isNaN(dot) || dot <= 0) {
      setError('La dotación debe ser un número mayor a 0')
      return false
    }
    if (editando) {
      const dotAnterior = editando.dotacion || 0
      if (dot - dotAnterior > dotacionDisponible) {
        setError(`Dotación excede el disponible (${dotacionDisponible + dotAnterior} trabajadores restantes para asignar)`)
        return false
      }
    } else {
      if (dot > dotacionDisponible) {
        setError(`Dotación excede el disponible (${dotacionDisponible} trabajadores restantes para asignar)`)
        return false
      }
    }
    return true
  }

  // Guardar centro (nuevo o edición)
  const handleGuardar = () => {
    if (!validarForm()) return

    const perfilSeleccionado = PERFILES.find(p => p.id === nuevoPerfil)
    const centroData = {
      organizacion_id: orgId,
      nombre: nuevoNombre.trim(),
      dotacion: parseInt(nuevaDotacion),
      perfil_puesto: nuevoPerfil,
      carga_base: perfilSeleccionado?.carga || 0.5,
    }

    if (editando) {
      updateCentroMutation.mutate({ id: editando.id, updatedCentro: centroData })
    } else {
      createCentroMutation.mutate(centroData)
    }
  }

  const handleEditar = (centro) => {
    setEditando(centro)
    setNuevoNombre(centro.nombre)
    setNuevaDotacion(String(centro.dotacion))
    setNuevoPerfil(centro.perfil_puesto || 'oficina')
    setMostrarForm(true)
  }

  const handleEliminar = (centro) => {
    if (confirm(`¿Está seguro de eliminar el centro "${centro.nombre}"?`)) {
      deleteCentroMutation.mutate(centro.id)
    }
  }

  const handleCancelar = () => {
    setEditando(null)
    setNuevoNombre('')
    setNuevaDotacion('')
    setNuevoPerfil('oficina')
    setMostrarForm(false)
    setError(null)
  }

  if (isLoading) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <Skeleton className="h-5 w-44 mb-4" />
        {[1,2,3].map(i => <Skeleton key={i} className="h-12 w-full mb-2 rounded-lg" />)}
      </div>
    )
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200">
      <div className="px-5 py-4 border-b border-gray-100">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-sm font-semibold text-gray-900 flex items-center gap-2">
              <Building2 size={15} className="text-voxmi-600" />
              Centros de costo
            </h2>
            <p className="text-xs text-gray-400 mt-0.5">
              {dotacionTotal > 0 ? (
                <>Dotación total: {dotacionTotal} · Asignada: {dotacionAsignada} · Libre: {dotacionDisponible}</>
              ) : 'Configure la dotación total primero'}
            </p>
          </div>
          {!mostrarForm && (
            <Button
              size="sm"
              variant="outline"
              onClick={() => setMostrarForm(true)}
              className="text-xs"
            >
              <Plus size={12} className="mr-1" />
              Agregar centro
            </Button>
          )}
        </div>
      </div>

      {/* Tabla de centros */}
      <div className="divide-y divide-gray-100">
        {centros.length === 0 && !mostrarForm && (
          <div className="p-8 text-center">
            <Building2 size={28} className="text-gray-300 mx-auto mb-3" />
            <p className="text-sm text-gray-500 mb-1">No hay centros de costo configurados</p>
            <p className="text-xs text-gray-400">
              Agregue al menos un centro de costo para ejecutar simulaciones.
            </p>
          </div>
        )}

        {centros.map((centro) => (
          <div key={centro.id} className="flex items-center justify-between px-5 py-3.5">
            <div className="flex-1">
              <p className="text-sm font-medium text-gray-900">{centro.nombre}</p>
              <p className="text-xs text-gray-500">
                {centro.dotacion} trabajadores · {PERFILES.find(p => p.id === centro.perfil_puesto)?.nombre || centro.perfil_puesto} · Carga base: {centro.carga_base}
              </p>
            </div>
            <div className="flex items-center gap-1">
              <Button
                variant="ghost" size="icon" className="h-7 w-7"
                onClick={() => handleEditar(centro)}
                title="Editar"
              >
                <Pencil size={13} />
              </Button>
              <Button
                variant="ghost" size="icon" className="h-7 w-7 text-red-500 hover:text-red-700"
                onClick={() => handleEliminar(centro)}
                title="Eliminar"
              >
                <Trash2 size={13} />
              </Button>
            </div>
          </div>
        ))}
      </div>

      {/* Formulario de edición/creación */}
      {mostrarForm && (
        <div className="p-5 border-t border-gray-200 bg-gray-50 rounded-b-xl">
          <h3 className="text-xs font-semibold text-gray-700 mb-3">
            {editando ? 'Editar centro de costo' : 'Nuevo centro de costo'}
          </h3>
          
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="space-y-1.5">
              <Label className="text-xs">Nombre</Label>
              <Input
                value={nuevoNombre}
                onChange={(e) => setNuevoNombre(e.target.value)}
                placeholder="Ej: Oficina Central"
                className="text-sm h-9"
                disabled={createCentroMutation.isPending || updateCentroMutation.isPending}
              />
            </div>
            
            <div className="space-y-1.5">
              <Label className="text-xs">Dotación</Label>
              <Input
                type="number"
                value={nuevaDotacion}
                onChange={(e) => setNuevaDotacion(e.target.value)}
                placeholder="N° trabajadores"
                className="text-sm h-9"
                min="1"
                max={dotacionDisponible + (editando?.dotacion || 0)}
                disabled={createCentroMutation.isPending || updateCentroMutation.isPending}
              />
            </div>
            
            <div className="space-y-1.5">
              <Label className="text-xs">Perfil de puesto</Label>
              <Select 
                value={nuevoPerfil} 
                onValueChange={setNuevoPerfil}
                disabled={createCentroMutation.isPending || updateCentroMutation.isPending}
              >
                <SelectTrigger className="text-sm h-9">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {PERFILES.map(p => (
                    <SelectItem key={p.id} value={p.id} className="text-sm">
                      {p.nombre} (carga: {p.carga})
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>

          {/* Carga base asignada */}
          <div className="text-xs text-gray-500 mt-3">
            Carga base asignada: <span className="font-medium text-gray-700">
              {PERFILES.find(p => p.id === nuevoPerfil)?.carga || 0.5}
            </span> (según perfil seleccionado)
            <p className="text-[11px] text-gray-400 mt-1">
              Valor de referencia según perfil de puesto (MT Capítulo 7.1).
              Se ajusta automáticamente con datos CEAL-SM propios.
            </p>
          </div>
          {/* Error */}
          {error && (
            <div className="flex items-center gap-2 mt-3 text-xs text-red-600">
              <AlertCircle size={12} />
              {error}
            </div>
          )}

          {/* Botones */}
          <div className="flex justify-end gap-2 mt-4">
            <Button variant="outline" size="sm" onClick={handleCancelar}>
              Cancelar
            </Button>
            <Button 
              size="sm" 
              onClick={handleGuardar} 
              className="bg-voxmi-700 hover:bg-voxmi-600"
              disabled={createCentroMutation.isPending || updateCentroMutation.isPending}
            >
              {createCentroMutation.isPending || updateCentroMutation.isPending 
                ? 'Guardando...' 
                : editando ? 'Actualizar' : 'Guardar'}
            </Button>
          </div>
        </div>
      )}
    </div>
  )
}