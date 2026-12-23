// frontend/src/components/oal/BriefingPreVisita.jsx
import React, { useState, useEffect } from 'react';
import { useMutual } from '../../hooks/useMutual';

const BriefingPreVisita = ({ orgId, ccId }) => {
  const { getBriefingPreVisita, loading: mutualLoading } = useMutual();
  const [briefing, setBriefing] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchBriefing = async () => {
      if (!orgId || !ccId) {
        setBriefing(null);
        return;
      }

      try {
        setLoading(true);
        const data = await getBriefingPreVisita(ccId);
        setBriefing(data);
        setError(null);
      } catch (err) {
        console.error('Error al obtener briefing:', err);
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchBriefing();
  }, [orgId, ccId, getBriefingPreVisita]);

  const getPrioridadColor = (prioridad) => {
    const colors = {
      'CRITICA': 'bg-red-100 text-red-700 border-red-200',
      'ALTA': 'bg-orange-100 text-orange-700 border-orange-200',
      'MEDIA': 'bg-yellow-100 text-yellow-700 border-yellow-200',
      'BAJA': 'bg-green-100 text-green-700 border-green-200'
    };
    return colors[prioridad] || 'bg-gray-100 text-gray-700';
  };

  if (!orgId || !ccId) {
    return (
      <div className="bg-white rounded-lg border border-gray-200 p-4">
        <h3 className="text-sm font-semibold text-gray-700 mb-3">
          Briefing Pre-Visita
        </h3>
        <div className="text-center py-6">
          <p className="text-sm text-gray-500">
            Selecciona un centro de costo para ver el briefing
          </p>
          <p className="text-xs text-gray-400 mt-1">
            Haz clic en cualquier centro de costo del ranking
          </p>
        </div>
      </div>
    );
  }

  if (loading || mutualLoading) {
    return (
      <div className="bg-white rounded-lg border border-gray-200 p-4 animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-1/3 mb-4"></div>
        <div className="space-y-2">
          <div className="h-3 bg-gray-200 rounded w-full"></div>
          <div className="h-3 bg-gray-200 rounded w-3/4"></div>
          <div className="h-3 bg-gray-200 rounded w-1/2"></div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-white rounded-lg border border-red-200 p-4">
        <p className="text-red-600 text-sm">Error al cargar briefing: {error}</p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-4">
      <h3 className="text-sm font-semibold text-gray-700 mb-3 flex items-center justify-between">
        <span>Briefing Pre-Visita</span>
        {briefing?.prioridad && (
          <span className={`text-xs px-2 py-0.5 rounded-full font-medium border ${getPrioridadColor(briefing.prioridad)}`}>
            {briefing.prioridad}
          </span>
        )}
      </h3>
      
      <div className="space-y-2 text-sm">
        <div className="flex justify-between">
          <span className="text-gray-500">Organización:</span>
          <span className="font-medium">{orgId}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-gray-500">Centro de Costo:</span>
          <span className="font-medium">{ccId}</span>
        </div>
        
        {briefing && (
          <>
            <div className="bg-gray-50 p-3 rounded-lg mt-3">
              <p className="text-xs font-medium text-gray-700 mb-2">📋 Checklist de Preparación</p>
              <ul className="space-y-1">
                {briefing.checklist?.map((item, idx) => (
                  <li key={idx} className="text-xs text-gray-600 flex items-start gap-2">
                    <span className="text-green-500">✓</span>
                    {item}
                  </li>
                ))}
              </ul>
            </div>

            {briefing.recomendaciones && briefing.recomendaciones.length > 0 && (
              <div className="bg-blue-50 p-3 rounded-lg mt-2">
                <p className="text-xs font-medium text-blue-700 mb-2">💡 Recomendaciones</p>
                <ul className="space-y-1">
                  {briefing.recomendaciones.map((rec, idx) => (
                    <li key={idx} className="text-xs text-blue-600">
                      • {rec}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
};

export default BriefingPreVisita;