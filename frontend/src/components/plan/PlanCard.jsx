// frontend/src/components/plan/PlanCard.jsx
import React from 'react';
import { Link } from 'react-router-dom';
import { Calendar, Users, ArrowRight } from 'lucide-react';
import PlanStatusBadge from './PlanStatusBadge';

const PlanCard = ({ plan }) => {
  const fechaInicio = plan.fecha_inicio ? new Date(plan.fecha_inicio).toLocaleDateString() : '-';
  const fechaFin = plan.fecha_fin_esperada ? new Date(plan.fecha_fin_esperada).toLocaleDateString() : '-';
  
  return (
    <Link to={`/plan-mejoramiento/${plan.id}`} className="block">
      <div className="bg-white border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
        <div className="flex items-start justify-between">
          <div className="flex-1 min-w-0">
            <h4 className="text-sm font-medium text-gray-900 truncate">{plan.nombre}</h4>
            <p className="text-xs text-gray-500 mt-1 truncate">{plan.descripcion || 'Sin descripción'}</p>
          </div>
          <PlanStatusBadge estado={plan.estado} />
        </div>
        
        <div className="mt-3 flex items-center gap-4 text-xs text-gray-500">
          <span className="flex items-center gap-1">
            <Calendar size={14} />
            {fechaInicio} → {fechaFin}
          </span>
          {plan.cda_integrantes && (
            <span className="flex items-center gap-1">
              <Users size={14} />
              {Array.isArray(plan.cda_integrantes) ? plan.cda_integrantes.length : 0} miembros
            </span>
          )}
        </div>
        
        <div className="mt-3 flex items-center justify-between">
          <span className="text-xs text-gray-400">
            {plan.created_at ? new Date(plan.created_at).toLocaleDateString() : ''}
          </span>
          <ArrowRight size={16} className="text-gray-400" />
        </div>
      </div>
    </Link>
  );
};

export default PlanCard;