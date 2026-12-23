// frontend/src/pages/plan/PlanForm.jsx
import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, Save, X } from 'lucide-react';
import { usePlanMejoramiento } from '../../hooks/usePlanMejoramiento';
import { useAuthStore } from '../../lib/store';

const PlanForm = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const orgId = useAuthStore((s) => s.getOrgId());
  const { crearPlan, actualizarPlan, obtenerPlan, loading } = usePlanMejoramiento();
  
  const isEditing = !!id;
  
  const [formData, setFormData] = useState({
    organizacion_id: orgId,
    centro_trabajo_id: '',
    ciclo_vigilancia_id: '',
    nombre: '',
    descripcion: '',
    politica_vinculo: '',
    cda_integrantes: [],
    diagnostico_resumen: '',
    fecha_diagnostico: '',
    analisis_cualitativo: '',
    origen_riesgo: '',
    factores_protectores: {},
    fecha_inicio: '',
    fecha_fin_esperada: '',
    plan_difusion: '',
    fecha_difusion: '',
    estado: 'borrador'
  });
  
  const [loadingData, setLoadingData] = useState(false);
  const [error, setError] = useState(null);

  // Cargar datos si es edición
  useEffect(() => {
    if (isEditing) {
      setLoadingData(true);
      obtenerPlan(id, false).then((data) => {
        if (data) {
          setFormData({
            organizacion_id: data.organizacion_id || orgId,
            centro_trabajo_id: data.centro_trabajo_id || '',
            ciclo_vigilancia_id: data.ciclo_vigilancia_id || '',
            nombre: data.nombre || '',
            descripcion: data.descripcion || '',
            politica_vinculo: data.politica_vinculo || '',
            cda_integrantes: data.cda_integrantes || [],
            diagnostico_resumen: data.diagnostico_resumen || '',
            fecha_diagnostico: data.fecha_diagnostico || '',
            analisis_cualitativo: data.analisis_cualitativo || '',
            origen_riesgo: data.origen_riesgo || '',
            factores_protectores: data.factores_protectores || {},
            fecha_inicio: data.fecha_inicio || '',
            fecha_fin_esperada: data.fecha_fin_esperada || '',
            plan_difusion: data.plan_difusion || '',
            fecha_difusion: data.fecha_difusion || '',
            estado: data.estado || 'borrador'
          });
        }
        setLoadingData(false);
      });
    }
  }, [id, isEditing, orgId, obtenerPlan]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
  e.preventDefault();
  setError(null);
  
  try {
    let result;
    if (isEditing) {
      result = await actualizarPlan(id, formData);
    } else {
      result = await crearPlan(formData);
    }
    
    if (result) {
      navigate('/empresa/plan-mejoramiento');  // <-- AQUÍ DEBE IR, NO A DASHBOARD
    } else {
      setError('Error al guardar el plan');
    }
  } catch (err) {
    setError(err.message || 'Error al guardar el plan');
    console.error('Error al guardar:', err);
  }
};

  const handleCancel = () => {
  navigate('/empresa/plan-mejoramiento');  // <-- A DASHBOARD?
};

  if (loadingData) {
    return (
      <div className="flex justify-center py-12">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-cyan-600"></div>
      </div>
    );
  }

  return (
    <div className="p-6">
      {/* Header */}
      <div className="flex items-center gap-4 mb-6">
        <button
          onClick={handleCancel}
          className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
        >
          <ArrowLeft size={20} className="text-gray-600" />
        </button>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            {isEditing ? 'Editar Plan de Mejoramiento' : 'Nuevo Plan de Mejoramiento'}
          </h1>
          <p className="text-sm text-gray-500 mt-1">
            Plan Plurianual de Mejoramiento de los Entornos de Trabajo (SUSESO - Etapa 2)
          </p>
        </div>
      </div>

      {/* Formulario */}
      <form onSubmit={handleSubmit} className="space-y-6">
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 p-4 rounded-lg">
            {error}
          </div>
        )}

        <div className="bg-white border border-gray-200 rounded-lg p-6 space-y-4">
          <h3 className="text-sm font-semibold text-gray-900">1. Antecedentes y Contexto</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Nombre del Plan *
              </label>
              <input
                type="text"
                name="nombre"
                value={formData.nombre}
                onChange={handleChange}
                required
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent"
                placeholder="Ej: Plan de Mejoramiento 2026-2027"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Vínculo con Política de Gestión
              </label>
              <input
                type="text"
                name="politica_vinculo"
                value={formData.politica_vinculo}
                onChange={handleChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent"
                placeholder="Política de Gestión de Riesgos Psicosociales"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Descripción del Plan
            </label>
            <textarea
              name="descripcion"
              value={formData.descripcion}
              onChange={handleChange}
              rows={3}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent"
              placeholder="Descripción general del plan de mejoramiento..."
            />
          </div>
        </div>

        <div className="bg-white border border-gray-200 rounded-lg p-6 space-y-4">
          <h3 className="text-sm font-semibold text-gray-900">2. Plazos y Temporalidad (SUSESO)</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Fecha de Inicio
              </label>
              <input
                type="date"
                name="fecha_inicio"
                value={formData.fecha_inicio}
                onChange={handleChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Fecha Fin Esperada (270 o 360 días)
              </label>
              <input
                type="date"
                name="fecha_fin_esperada"
                value={formData.fecha_fin_esperada}
                onChange={handleChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent"
              />
            </div>
          </div>
        </div>

        <div className="bg-white border border-gray-200 rounded-lg p-6 space-y-4">
          <h3 className="text-sm font-semibold text-gray-900">3. Análisis y Diagnóstico</h3>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Resumen del Diagnóstico CEAL-SM
            </label>
            <textarea
              name="diagnostico_resumen"
              value={formData.diagnostico_resumen}
              onChange={handleChange}
              rows={3}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent"
              placeholder="Resumen de los hallazgos del diagnóstico..."
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Análisis Cualitativo (Grupos de Discusión)
            </label>
            <textarea
              name="analisis_cualitativo"
              value={formData.analisis_cualitativo}
              onChange={handleChange}
              rows={3}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent"
              placeholder="Hallazgos de los grupos de discusión..."
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Origen del Riesgo
            </label>
            <select
              name="origen_riesgo"
              value={formData.origen_riesgo}
              onChange={handleChange}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent"
            >
              <option value="">Seleccionar...</option>
              <option value="organizacion">Organización del trabajo</option>
              <option value="liderazgo">Liderazgo</option>
              <option value="procesos">Procesos ineficientes</option>
              <option value="herramientas">Falta de herramientas</option>
              <option value="otros">Otros</option>
            </select>
          </div>
        </div>

        <div className="bg-white border border-gray-200 rounded-lg p-6 space-y-4">
          <h3 className="text-sm font-semibold text-gray-900">4. Difusión</h3>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Plan de Difusión
            </label>
            <textarea
              name="plan_difusion"
              value={formData.plan_difusion}
              onChange={handleChange}
              rows={2}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent"
              placeholder="Plan de comunicación del plan a todo el personal..."
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Fecha de Difusión
            </label>
            <input
              type="date"
              name="fecha_difusion"
              value={formData.fecha_difusion}
              onChange={handleChange}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent"
            />
          </div>
        </div>

        {/* Estado (solo visible en edición) */}
        {isEditing && (
          <div className="bg-white border border-gray-200 rounded-lg p-6">
            <h3 className="text-sm font-semibold text-gray-900 mb-4">Estado del Plan</h3>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Estado Actual
              </label>
              <select
                name="estado"
                value={formData.estado}
                onChange={handleChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent"
              >
                <option value="borrador">Borrador</option>
                <option value="en_revision_cda">En revisión CDA</option>
                <option value="pendiente_otf">Pendiente OTF</option>
                <option value="otf_aprobado">OTF Aprobado</option>
                <option value="pendiente_resolucion">Pendiente Resolución</option>
                <option value="aprobado">Aprobado</option>
                <option value="en_curso">En curso</option>
                <option value="completado">Completado</option>
                <option value="cancelado">Cancelado</option>
              </select>
            </div>
          </div>
        )}

        {/* Botones */}
        <div className="flex items-center justify-end gap-3">
          <button
            type="button"
            onClick={handleCancel}
            className="px-4 py-2 text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
          >
            Cancelar
          </button>
          <button
            type="submit"
            disabled={loading}
            className="flex items-center gap-2 px-6 py-2 bg-cyan-600 text-white rounded-lg hover:bg-cyan-700 transition-colors disabled:opacity-50"
          >
            <Save size={18} />
            {loading ? 'Guardando...' : isEditing ? 'Actualizar Plan' : 'Crear Plan'}
          </button>
        </div>
      </form>
    </div>
  );
};

export default PlanForm;