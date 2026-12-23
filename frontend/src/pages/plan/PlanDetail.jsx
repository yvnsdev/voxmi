// frontend/src/pages/plan/PlanDetail.jsx
import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { 
  ArrowLeft, Edit, Calendar, Users, FileText, 
  ChevronRight, Building, ClipboardList, 
  CheckSquare, AlertCircle, FileSpreadsheet,
  Clock, User, ShieldCheck, Award, Download,
  Upload, Link as LinkIcon, Lightbulb
} from 'lucide-react';
import { usePlanMejoramiento } from '../../hooks/usePlanMejoramiento';
import PlanStatusBadge from '../../components/plan/PlanStatusBadge';
import { useAuthStore } from '../../lib/store';

const PlanDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { obtenerPlan, loading } = usePlanMejoramiento();
  const token = useAuthStore((s) => s.accessToken);
  
  const [plan, setPlan] = useState(null);
  const [loadingData, setLoadingData] = useState(true);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('medidas');
  const [importandoCEAL, setImportandoCEAL] = useState(false);
  const [vinculandoMedidas, setVinculandoMedidas] = useState(false);

  useEffect(() => {
    if (id) {
      cargarPlan();
    }
  }, [id]);

  const cargarDimensionesYMedidas = async (planId) => {
    try {
      // Cargar dimensiones
      const dimsResponse = await fetch(`/api/plan-mejoramiento/${planId}/dimensiones`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      const dimsData = await dimsResponse.json();
      
      // Cargar medidas
      const medResponse = await fetch(`/api/plan-mejoramiento/${planId}/medidas`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      const medData = await medResponse.json();
      
      // Cargar grupos de discusión
      const gruposResponse = await fetch(`/api/plan-mejoramiento/${planId}/grupos-discusion`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      const gruposData = await gruposResponse.json();
      
      // Cargar difusiones
      const difusionesResponse = await fetch(`/api/plan-mejoramiento/${planId}/difusiones`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      const difusionesData = await difusionesResponse.json();
      
      setPlan(prev => ({
        ...prev,
        dimensiones: dimsData.success ? dimsData.data : [],
        medidas: medData.success ? medData.data : [],
        grupos_discusion: gruposData.success ? gruposData.data : [],
        difusiones: difusionesData.success ? difusionesData.data : []
      }));
    } catch (error) {
      console.error('Error cargando dimensiones/medidas:', error);
    }
  };

  const cargarPlan = async () => {
    setLoadingData(true);
    setError(null);
    try {
      // Obtener el plan básico (sin relaciones)
      const data = await obtenerPlan(id, false);
      if (data) {
        // Estructurar los datos para el frontend
        setPlan({
          plan: data,
          dimensiones: [],
          medidas: [],
          grupos_discusion: [],
          difusiones: []
        });
        
        // Cargar dimensiones, medidas y otras relaciones por separado
        await cargarDimensionesYMedidas(id);
      } else {
        setError('No se encontró el plan');
      }
    } catch (err) {
      setError('Error al cargar el plan');
      console.error('Error cargando plan:', err);
    } finally {
      setLoadingData(false);
    }
  };

  const handleImportarCEAL = async () => {
    if (!window.confirm('¿Importar dimensiones CEAL-SM al plan? Esto agregará las dimensiones del diagnóstico.')) return;
    
    setImportandoCEAL(true);
    try {
      const response = await fetch(`/api/plan-mejoramiento/${id}/importar-ceal`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });
      const data = await response.json();
      if (data.success) {
        alert(`✅ Se importaron ${data.data.importadas} dimensiones CEAL-SM`);
        await cargarPlan();
      } else {
        alert(`❌ Error: ${data.error?.message || 'Error al importar'}`);
      }
    } catch (error) {
      alert('❌ Error al importar dimensiones');
    } finally {
      setImportandoCEAL(false);
    }
  };

  const handleVincularMedidas = async () => {
    if (!window.confirm('¿Vincular medidas de intervención existentes al plan?')) return;
    
    setVinculandoMedidas(true);
    try {
      const response = await fetch(`/api/plan-mejoramiento/${id}/vincular-medidas`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });
      const data = await response.json();
      if (data.success) {
        alert(`✅ Se vincularon ${data.data.vinculadas} medidas existentes`);
        await cargarPlan();
      } else {
        alert(`❌ Error: ${data.error?.message || 'Error al vincular'}`);
      }
    } catch (error) {
      alert('❌ Error al vincular medidas');
    } finally {
      setVinculandoMedidas(false);
    }
  };

  if (loadingData) {
    return (
      <div className="flex justify-center py-12">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-cyan-600"></div>
      </div>
    );
  }

  if (error || !plan) {
    return (
      <div className="p-6">
        <div className="bg-red-50 border border-red-200 text-red-700 p-4 rounded-lg">
          {error || 'Plan no encontrado'}
        </div>
      </div>
    );
  }

  // Extraer datos del plan
  const planData = plan.plan || plan;
  const dimensiones = plan.dimensiones || [];
  const medidas = plan.medidas || [];
  const grupos_discusion = plan.grupos_discusion || [];
  const difusiones = plan.difusiones || [];

  const estadoDisplay = {
    'borrador': 'Borrador',
    'en_revision_cda': 'En revisión CDA',
    'pendiente_otf': 'Pendiente OTF',
    'otf_aprobado': 'OTF Aprobado',
    'pendiente_resolucion': 'Pendiente Resolución',
    'aprobado': 'Aprobado',
    'en_curso': 'En curso',
    'completado': 'Completado',
    'cancelado': 'Cancelado'
  };

  // Contar dimensiones por clasificación
  const dimsRojo = dimensiones.filter(d => d.clasificacion === 'rojo').length;
  const dimsAmarillo = dimensiones.filter(d => d.clasificacion === 'amarillo').length;
  const dimsVerde = dimensiones.filter(d => d.clasificacion === 'verde').length;

  return (
    <div className="p-6 max-w-7xl mx-auto">
      {/* HEADER */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-4">
          <button
            onClick={() => navigate('/empresa/plan-mejoramiento')}
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <ArrowLeft size={20} className="text-gray-600" />
          </button>
          <div>
            <div className="flex items-center gap-3">
              <h1 className="text-2xl font-bold text-gray-900">{planData.nombre}</h1>
              <PlanStatusBadge estado={planData.estado} />
            </div>
            <p className="text-sm text-gray-500 mt-1">
              Plan Plurianual de Mejoramiento de los Entornos de Trabajo (SUSESO - Etapa 2)
            </p>
          </div>
        </div>
        <div className="flex items-center gap-3 flex-wrap">
          <button
            onClick={handleImportarCEAL}
            disabled={importandoCEAL}
            className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors disabled:opacity-50"
          >
            {importandoCEAL ? (
              <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent" />
            ) : (
              <Upload size={18} />
            )}
            Importar CEAL
          </button>
          <button
            onClick={handleVincularMedidas}
            disabled={vinculandoMedidas}
            className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50"
          >
            {vinculandoMedidas ? (
              <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent" />
            ) : (
              <LinkIcon size={18} />
            )}
            Vincular Medidas
          </button>
          <button className="flex items-center gap-2 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors">
            <Lightbulb size={18} />
            Sugerir Medidas
          </button>
          <Link
            to={`/empresa/plan-mejoramiento/${id}/editar`}
            className="flex items-center gap-2 px-4 py-2 bg-cyan-600 text-white rounded-lg hover:bg-cyan-700 transition-colors"
          >
            <Edit size={18} />
            Editar Plan
          </Link>
        </div>
      </div>

      {/* RESUMEN DE DIMENSIONES IMPORTADAS */}
      {dimensiones.length > 0 && (
        <div className="bg-white border border-gray-200 rounded-lg p-4 mb-6">
          <div className="flex items-center justify-between">
            <span className="text-sm font-medium text-gray-700">
              📊 Dimensiones importadas: {dimensiones.length}
            </span>
            <div className="flex items-center gap-4 text-sm">
              <span className="flex items-center gap-1">
                <span className="w-3 h-3 rounded-full bg-red-500 inline-block"></span>
                {dimsRojo} Alto
              </span>
              <span className="flex items-center gap-1">
                <span className="w-3 h-3 rounded-full bg-yellow-500 inline-block"></span>
                {dimsAmarillo} Medio
              </span>
              <span className="flex items-center gap-1">
                <span className="w-3 h-3 rounded-full bg-green-500 inline-block"></span>
                {dimsVerde} Bajo
              </span>
            </div>
          </div>
        </div>
      )}

      {/* 1. ANTECEDENTES Y CONTEXTO INSTITUCIONAL */}
      <div className="bg-white border border-gray-200 rounded-lg p-6 mb-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
          <Building size={20} className="text-cyan-600" />
          1. Antecedentes y Contexto Institucional
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-gray-50 rounded-lg p-4">
            <p className="text-xs text-gray-500 uppercase">Centro de Trabajo</p>
            <p className="text-sm font-medium text-gray-900 mt-1">
              {planData.centro_trabajo_id || 'Organización completa'}
            </p>
          </div>
          <div className="bg-gray-50 rounded-lg p-4">
            <p className="text-xs text-gray-500 uppercase">Ciclo de Vigilancia</p>
            <p className="text-sm font-medium text-gray-900 mt-1">
              {planData.ciclo_vigilancia_id ? planData.ciclo_vigilancia_id.substring(0, 8) + '...' : 'No asignado'}
            </p>
          </div>
          <div className="bg-gray-50 rounded-lg p-4">
            <p className="text-xs text-gray-500 uppercase">Vínculo con Política</p>
            <p className="text-sm font-medium text-gray-900 mt-1">
              {planData.politica_vinculo || 'No especificado'}
            </p>
          </div>
        </div>
        {planData.cda_integrantes && planData.cda_integrantes.length > 0 && (
          <div className="mt-4 bg-gray-50 rounded-lg p-4">
            <p className="text-xs text-gray-500 uppercase">Comité de Aplicación (CdA)</p>
            <div className="flex flex-wrap gap-2 mt-1">
              {planData.cda_integrantes.map((integrante, idx) => (
                <span key={idx} className="text-sm bg-white px-3 py-1 rounded-full border border-gray-200">
                  {integrante.nombre || integrante}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* 2. DIAGNÓSTICO DE BASE */}
      <div className="bg-white border border-gray-200 rounded-lg p-6 mb-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
          <ClipboardList size={20} className="text-cyan-600" />
          2. Diagnóstico de Base (Fundamentación Cuantitativa)
        </h2>
        
        {planData.diagnostico_resumen && (
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
            <p className="text-sm text-blue-800">{planData.diagnostico_resumen}</p>
          </div>
        )}

        {dimensiones.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Dimensión</th>
                  <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">% Riesgo Alto</th>
                  <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Clasificación</th>
                  <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Medidas</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                {dimensiones.map((dim) => {
                  const medidasDim = medidas.filter(m => m.dimension === dim.dimension);
                  return (
                    <tr key={dim.id} className="hover:bg-gray-50">
                      <td className="px-4 py-3 font-medium text-gray-900">{dim.dimension_nombre || dim.dimension}</td>
                      <td className="px-4 py-3 text-gray-600">{dim.pct_riesgo_alto}%</td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                          dim.clasificacion === 'rojo' ? 'bg-red-100 text-red-700' :
                          dim.clasificacion === 'amarillo' ? 'bg-yellow-100 text-yellow-700' :
                          'bg-green-100 text-green-700'
                        }`}>
                          {dim.clasificacion === 'rojo' ? '🔴 Alto' :
                           dim.clasificacion === 'amarillo' ? '🟡 Medio' :
                           '🟢 Bajo'}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-gray-500">
                        {medidasDim.length > 0 ? (
                          <span className="text-green-600">✅ {medidasDim.length} medida(s)</span>
                        ) : (
                          <span className="text-gray-400">Sin medidas</span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="bg-gray-50 border border-gray-200 rounded-lg p-4 text-center">
            <p className="text-gray-500">No hay dimensiones en riesgo registradas</p>
            <p className="text-xs text-gray-400 mt-1">
              Haz clic en "Importar CEAL" para cargar las dimensiones del diagnóstico
            </p>
          </div>
        )}
      </div>

      {/* 3. ANÁLISIS CUALITATIVO */}
      <div className="bg-white border border-gray-200 rounded-lg p-6 mb-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
          <Users size={20} className="text-cyan-600" />
          3. Análisis Cualitativo (Fundamentación Participativa)
        </h2>
        
        {grupos_discusion.length > 0 && (
          <div className="space-y-3">
            {grupos_discusion.map((grupo) => (
              <div key={grupo.id} className="bg-gray-50 rounded-lg p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-gray-900">{grupo.tema || 'Grupo de Discusión'}</p>
                    <p className="text-xs text-gray-500">{grupo.fecha}</p>
                  </div>
                  {grupo.acta_url && (
                    <a href={grupo.acta_url} target="_blank" rel="noopener noreferrer" className="text-cyan-600 hover:text-cyan-700 text-sm">
                      Ver Acta
                    </a>
                  )}
                </div>
                {grupo.hallazgos && (
                  <p className="text-sm text-gray-600 mt-2">{grupo.hallazgos}</p>
                )}
                {grupo.conclusiones && (
                  <div className="mt-2 bg-white rounded-lg p-3 border border-gray-200">
                    <p className="text-xs text-gray-500 uppercase">Conclusiones</p>
                    <p className="text-sm text-gray-700">{grupo.conclusiones}</p>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        {planData.analisis_cualitativo && !grupos_discusion.length && (
          <div className="bg-gray-50 rounded-lg p-4">
            <p className="text-sm text-gray-600">{planData.analisis_cualitativo}</p>
          </div>
        )}

        {!planData.analisis_cualitativo && grupos_discusion.length === 0 && (
          <div className="bg-gray-50 border border-gray-200 rounded-lg p-4 text-center">
            <p className="text-gray-500">No hay análisis cualitativo registrado</p>
            <p className="text-xs text-gray-400 mt-1">
              Agregue hallazgos de grupos de discusión desde la edición del plan
            </p>
          </div>
        )}

        {planData.origen_riesgo && (
          <div className="mt-4 bg-gray-50 rounded-lg p-4">
            <p className="text-xs text-gray-500 uppercase">Origen del Riesgo</p>
            <p className="text-sm font-medium text-gray-900 mt-1">{planData.origen_riesgo}</p>
          </div>
        )}
      </div>

      {/* 4. MATRIZ DEL PROGRAMA DE TRABAJO */}
      <div className="bg-white border border-gray-200 rounded-lg p-6 mb-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
          <CheckSquare size={20} className="text-cyan-600" />
          4. Matriz del Programa de Trabajo
        </h2>

        {medidas.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">Dimensión</th>
                  <th className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">Medida</th>
                  <th className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">Tipo</th>
                  <th className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">Estado</th>
                  <th className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">Progreso</th>
                  <th className="px-3 py-2 text-left text-xs font-medium text-gray-500 uppercase">Plazo</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                {medidas.map((medida) => (
                  <tr key={medida.id} className="hover:bg-gray-50">
                    <td className="px-3 py-3 font-medium text-gray-900">{medida.dimension}</td>
                    <td className="px-3 py-3 text-gray-600">{medida.descripcion}</td>
                    <td className="px-3 py-3">
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                        medida.tipo_medida === 'correctiva' ? 'bg-red-100 text-red-700' : 'bg-blue-100 text-blue-700'
                      }`}>
                        {medida.tipo_medida}
                      </span>
                      {medida.es_prescripcion_oal && (
                        <span className="ml-1 px-1.5 py-0.5 rounded text-[10px] bg-orange-100 text-orange-700 font-medium">
                          OAL
                        </span>
                      )}
                    </td>
                    <td className="px-3 py-3">
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                        medida.estado === 'completado' ? 'bg-green-100 text-green-700' :
                        medida.estado === 'en_curso' ? 'bg-blue-100 text-blue-700' :
                        medida.estado === 'pendiente' ? 'bg-yellow-100 text-yellow-700' :
                        'bg-gray-100 text-gray-700'
                      }`}>
                        {medida.estado}
                      </span>
                    </td>
                    <td className="px-3 py-3">
                      <div className="flex items-center gap-2">
                        <div className="w-16 h-1.5 bg-gray-200 rounded-full overflow-hidden">
                          <div 
                            className="h-full bg-cyan-600 rounded-full transition-all"
                            style={{ width: `${medida.progreso || 0}%` }}
                          />
                        </div>
                        <span className="text-xs text-gray-500">{medida.progreso || 0}%</span>
                      </div>
                    </td>
                    <td className="px-3 py-3 text-gray-600">
                      {medida.plazo_tipo} ({medida.plazo_dias} días)
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="bg-gray-50 border border-gray-200 rounded-lg p-4 text-center">
            <p className="text-gray-500">No hay medidas registradas</p>
            <p className="text-xs text-gray-400 mt-1">
              Haz clic en "Vincular Medidas" para cargar medidas existentes o agrégalas desde la edición del plan
            </p>
          </div>
        )}
      </div>

      {/* 5. GESTIÓN DE FACTORES PROTECTORES */}
      <div className="bg-white border border-gray-200 rounded-lg p-6 mb-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
          <ShieldCheck size={20} className="text-cyan-600" />
          5. Gestión de Factores Protectores
        </h2>

        {dimensiones.filter(d => d.clasificacion === 'verde').length > 0 ? (
          <div className="bg-green-50 border border-green-200 rounded-lg p-4">
            <p className="text-sm text-green-800">Dimensiones con riesgo bajo (verde):</p>
            <div className="mt-2 flex flex-wrap gap-2">
              {dimensiones.filter(d => d.clasificacion === 'verde').map((dim) => (
                <span key={dim.id} className="bg-white px-3 py-1 rounded-full border border-green-200 text-sm">
                  {dim.dimension_nombre || dim.dimension}: {dim.pct_riesgo_alto}%
                </span>
              ))}
            </div>
          </div>
        ) : (
          <div className="bg-gray-50 border border-gray-200 rounded-lg p-4 text-center">
            <p className="text-gray-500">No hay factores protectores identificados</p>
            <p className="text-xs text-gray-400 mt-1">
              Importa dimensiones CEAL para identificar factores protectores
            </p>
          </div>
        )}
      </div>

      {/* 6. REQUISITOS DE VALIDACIÓN Y DIFUSIÓN */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
          <Award size={20} className="text-cyan-600" />
          6. Requisitos de Validación y Difusión
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="bg-gray-50 rounded-lg p-4">
            <p className="text-xs text-gray-500 uppercase">Evidencia de Participación</p>
            <div className="mt-2 space-y-1">
              {planData.cda_aprobacion_fecha ? (
                <p className="text-sm text-gray-700">
                  ✅ Aprobado CDA: {new Date(planData.cda_aprobacion_fecha).toLocaleDateString()}
                </p>
              ) : (
                <p className="text-sm text-gray-400">Pendiente aprobación CDA</p>
              )}
              {planData.cda_aprobacion_acta_url && (
                <a href={planData.cda_aprobacion_acta_url} target="_blank" rel="noopener noreferrer" className="text-cyan-600 hover:text-cyan-700 text-sm flex items-center gap-1">
                  <FileText size={14} /> Ver Acta CDA
                </a>
              )}
            </div>
          </div>

          <div className="bg-gray-50 rounded-lg p-4">
            <p className="text-xs text-gray-500 uppercase">Opinión Técnica Favorable (OTF)</p>
            <div className="mt-2 space-y-1">
              {planData.otf_aprobacion_fecha ? (
                <p className="text-sm text-gray-700">
                  ✅ OTF Aprobado: {new Date(planData.otf_aprobacion_fecha).toLocaleDateString()}
                </p>
              ) : (
                <p className="text-sm text-gray-400">Pendiente OTF</p>
              )}
              {planData.otf_numero && (
                <p className="text-sm text-gray-600">N° OTF: {planData.otf_numero}</p>
              )}
            </div>
          </div>

          <div className="bg-gray-50 rounded-lg p-4">
            <p className="text-xs text-gray-500 uppercase">Formalización Administrativa</p>
            <div className="mt-2 space-y-1">
              {planData.resolucion_exenta_numero ? (
                <>
                  <p className="text-sm text-gray-700">✅ Resolución Exenta N° {planData.resolucion_exenta_numero}</p>
                  <p className="text-xs text-gray-500">{planData.resolucion_exenta_fecha}</p>
                </>
              ) : (
                <p className="text-sm text-gray-400">Pendiente Resolución Exenta</p>
              )}
            </div>
          </div>

          <div className="bg-gray-50 rounded-lg p-4">
            <p className="text-xs text-gray-500 uppercase">Registro de Difusión</p>
            <div className="mt-2 space-y-1">
              {difusiones.length > 0 ? (
                difusiones.slice(0, 3).map((d, idx) => (
                  <div key={idx} className="flex items-center gap-2">
                    <span className="text-sm text-gray-700">{d.medio || 'Sin medio'}</span>
                    <span className="text-xs text-gray-400">{d.fecha}</span>
                  </div>
                ))
              ) : (
                <p className="text-sm text-gray-400">Pendiente registro de difusión</p>
              )}
              {difusiones.length > 3 && (
                <p className="text-xs text-gray-400">+ {difusiones.length - 3} más</p>
              )}
            </div>
          </div>
        </div>

        {planData.plan_difusion && (
          <div className="mt-4 bg-gray-50 rounded-lg p-4">
            <p className="text-xs text-gray-500 uppercase">Plan de Difusión</p>
            <p className="text-sm text-gray-700 mt-1">{planData.plan_difusion}</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default PlanDetail;