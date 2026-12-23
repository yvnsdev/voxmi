// frontend/src/components/plan/PlanStatusBadge.jsx
import React from 'react';

const ESTADO_CONFIG = {
  borrador: { label: 'Borrador', color: 'bg-gray-100 text-gray-700' },
  en_revision_cda: { label: 'En revisión CDA', color: 'bg-blue-100 text-blue-700' },
  pendiente_otf: { label: 'Pendiente OTF', color: 'bg-yellow-100 text-yellow-700' },
  otf_aprobado: { label: 'OTF Aprobado', color: 'bg-green-100 text-green-700' },
  pendiente_resolucion: { label: 'Pendiente Resolución', color: 'bg-orange-100 text-orange-700' },
  aprobado: { label: 'Aprobado', color: 'bg-emerald-100 text-emerald-700' },
  en_curso: { label: 'En curso', color: 'bg-cyan-100 text-cyan-700' },
  completado: { label: 'Completado', color: 'bg-indigo-100 text-indigo-700' },
  cancelado: { label: 'Cancelado', color: 'bg-red-100 text-red-700' }
};

const PlanStatusBadge = ({ estado }) => {
  const config = ESTADO_CONFIG[estado] || { label: estado || 'Desconocido', color: 'bg-gray-100 text-gray-700' };
  
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${config.color}`}>
      {config.label}
    </span>
  );
};

export default PlanStatusBadge;