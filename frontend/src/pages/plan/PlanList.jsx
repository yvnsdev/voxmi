// frontend/src/pages/plan/PlanList.jsx
import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Plus, Eye, Edit, Trash2, ChevronRight } from 'lucide-react';
import { usePlanMejoramiento } from '../../hooks/usePlanMejoramiento';
import PlanStatusBadge from '../../components/plan/PlanStatusBadge';
import { useAuthStore } from '../../lib/store';

const PlanList = () => {
  const { planes, loading, error, listarPlanes, eliminarPlan, obtenerResumen, resumen } = usePlanMejoramiento();
  const orgId = useAuthStore((s) => s.getOrgId());
  const [filtroEstado, setFiltroEstado] = useState('todos');

  useEffect(() => {
    listarPlanes();
    obtenerResumen();
  }, []);

  // Filtrar planes por estado
  const planesFiltrados = filtroEstado === 'todos' 
    ? planes 
    : planes.filter(p => p.estado === filtroEstado);

  // Estados disponibles para filtro
  const estados = ['todos', 'borrador', 'en_revision_cda', 'pendiente_otf', 'otf_aprobado', 'pendiente_resolucion', 'aprobado', 'en_curso', 'completado', 'cancelado'];

  // Contador por estado
  const contarPorEstado = (estado) => {
    if (estado === 'todos') return planes.length;
    return planes.filter(p => p.estado === estado).length;
  };

  const handleEliminar = async (id, nombre) => {
    if (window.confirm(`¿Eliminar el plan "${nombre}"? Esta acción no se puede deshacer.`)) {
      await eliminarPlan(id);
    }
  };

  return (
    <div className="p-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Plan de Mejoramiento</h1>
          <p className="text-sm text-gray-500 mt-1">
            Plan Plurianual de Mejoramiento de los Entornos de Trabajo (SUSESO - Etapa 2)
          </p>
        </div>
        <Link
          to="/empresa/plan-mejoramiento/nuevo"
          className="flex items-center gap-2 px-4 py-2 bg-cyan-600 text-white rounded-lg hover:bg-cyan-700 transition-colors"
        >
          <Plus size={18} />
          Nuevo Plan
        </Link>
      </div>

      {/* Resumen de estados */}
      <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-3 mb-6">
        {['borrador', 'en_revision_cda', 'pendiente_otf', 'aprobado', 'en_curso'].map(estado => (
          <div key={estado} className="bg-white rounded-lg border border-gray-200 p-3 text-center">
            <div className="text-2xl font-bold text-gray-900">{resumen[estado] || 0}</div>
            <div className="text-xs text-gray-500 capitalize">
              {estado === 'en_revision_cda' ? 'En revisión CDA' : 
               estado === 'pendiente_otf' ? 'Pendiente OTF' :
               estado === 'borrador' ? 'Borradores' :
               estado === 'aprobado' ? 'Aprobados' :
               estado === 'en_curso' ? 'En curso' : estado}
            </div>
          </div>
        ))}
        <div className="bg-white rounded-lg border border-gray-200 p-3 text-center">
          <div className="text-2xl font-bold text-gray-900">{planes.length}</div>
          <div className="text-xs text-gray-500">Total</div>
        </div>
      </div>

      {/* Filtros */}
      <div className="flex flex-wrap gap-2 mb-4">
        <span className="text-sm font-medium text-gray-700 mr-2">Filtrar:</span>
        {estados.map(estado => (
          <button
            key={estado}
            onClick={() => setFiltroEstado(estado)}
            className={`px-3 py-1 text-sm rounded-full transition-colors ${
              filtroEstado === estado
                ? 'bg-cyan-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            {estado === 'todos' ? 'Todos' : 
             estado === 'en_revision_cda' ? 'En revisión CDA' :
             estado === 'pendiente_otf' ? 'Pendiente OTF' :
             estado === 'borrador' ? 'Borradores' :
             estado === 'aprobado' ? 'Aprobados' :
             estado === 'en_curso' ? 'En curso' :
             estado === 'completado' ? 'Completados' :
             estado === 'cancelado' ? 'Cancelados' : estado}
            <span className="ml-1 text-xs opacity-70">({contarPorEstado(estado)})</span>
          </button>
        ))}
      </div>

      {/* Tabla de planes */}
      {loading ? (
        <div className="flex justify-center py-12">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-cyan-600"></div>
        </div>
      ) : error ? (
        <div className="bg-red-50 border border-red-200 text-red-700 p-4 rounded-lg">
          Error: {error}
        </div>
      ) : planesFiltrados.length === 0 ? (
        <div className="bg-gray-50 border border-gray-200 rounded-lg p-12 text-center">
          <p className="text-gray-500">No hay planes de mejoramiento</p>
          <p className="text-sm text-gray-400 mt-1">
            {filtroEstado === 'todos' 
              ? 'Crea el primer plan de mejoramiento para tu organización' 
              : `No hay planes en estado "${filtroEstado}"`}
          </p>
          {filtroEstado === 'todos' && (
            <Link
              to="/empresa/plan-mejoramiento/nuevo"
              className="inline-block mt-4 px-4 py-2 bg-cyan-600 text-white rounded-lg hover:bg-cyan-700"
            >
              Crear Plan
            </Link>
          )}
        </div>
      ) : (
        <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Nombre</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Estado</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">F. Inicio</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">F. Fin</th>
                <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {planesFiltrados.map((plan) => (
                <tr key={plan.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3">
                    <div>
                      <div className="font-medium text-gray-900">{plan.nombre}</div>
                      <div className="text-xs text-gray-500 truncate max-w-xs">
                        {plan.descripcion || 'Sin descripción'}
                      </div>
                    </div>
                  </td>
                  <td className="px-4 py-3">
                    <PlanStatusBadge estado={plan.estado} />
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-600">
                    {plan.fecha_inicio ? new Date(plan.fecha_inicio).toLocaleDateString() : '-'}
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-600">
                    {plan.fecha_fin_esperada ? new Date(plan.fecha_fin_esperada).toLocaleDateString() : '-'}
                  </td>
                  <td className="px-4 py-3 text-right">
                    <div className="flex items-center justify-end gap-2">
                      <Link
                        to={`/empresa/plan-mejoramiento/${plan.id}`}
                        className="p-1.5 text-gray-400 hover:text-cyan-600 hover:bg-cyan-50 rounded-lg transition-colors"
                        title="Ver detalles"
                      >
                        <Eye size={18} />
                      </Link>
                      <Link
                        to={`/empresa/plan-mejoramiento/${plan.id}/editar`}
                        className="p-1.5 text-gray-400 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
                        title="Editar"
                      >
                        <Edit size={18} />
                      </Link>
                      {(plan.estado === 'borrador' || plan.estado === 'cancelado') && (
                        <button
                          onClick={() => handleEliminar(plan.id, plan.nombre)}
                          className="p-1.5 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                          title="Eliminar"
                        >
                          <Trash2 size={18} />
                        </button>
                      )}
                      <Link
                        to={`/empresa/plan-mejoramiento/${plan.id}`}
                        className="p-1.5 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
                      >
                        <ChevronRight size={18} />
                      </Link>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default PlanList;