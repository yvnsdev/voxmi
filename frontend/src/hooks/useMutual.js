// frontend/src/hooks/useMutual.js
import { useState } from 'react';
import { useAuthStore } from '../lib/store';
import api from '../lib/api';

export const useMutual = () => {
  const [loading, setLoading] = useState(false);
  const orgId = useAuthStore((s) => s.getOrgId());

  // ================================================================
  // ENDPOINT ÚNICO: Obtiene TODOS los datos de una sola vez
  // ================================================================
  const getEstadoCompleto = async (organizationId) => {
    try {
      setLoading(true);
      const targetOrg = organizationId || orgId || 'aadc8505-fa4a-4749-aa9a-4406817cb670';
      const response = await api.get(`/api/mutual/estado-completo/${targetOrg}`, {
        timeout: 60000
      });
      if (response.data?.success === false) {
        throw new Error(response.data.error?.message || 'No se pudieron cargar los datos');
      }
      // Extraer data del wrapper
      return response.data?.data || response.data;
    } catch (error) {
      console.error('Error en getEstadoCompleto:', error);
      throw error;
    } finally {
      setLoading(false);
    }
  };

  // ================================================================
  // Score de Cartera
  // ================================================================
  const getScoreCartera = async () => {
    try {
      setLoading(true);
      const response = await api.get(`/api/mutual/cartera/score?org_id=${orgId || 'aadc8505-fa4a-4749-aa9a-4406817cb670'}`);
      return response.data?.data || response.data;
    } catch (error) {
      console.error('Error en getScoreCartera:', error);
      return null;
    } finally {
      setLoading(false);
    }
  };

  // ================================================================
  // Ranking de Empresas
  // ================================================================
  const getRankingEmpresas = async (limit = 5) => {
    try {
      setLoading(true);
      const response = await api.get(`/api/mutual/ranking/empresas?org_id=${orgId || 'aadc8505-fa4a-4749-aa9a-4406817cb670'}&top_n=${limit}`);
      const data = response.data?.data || response.data;
      return Array.isArray(data) ? data : [];
    } catch (error) {
      console.error('Error en getRankingEmpresas:', error);
      return [];
    } finally {
      setLoading(false);
    }
  };

  // ================================================================
  // Ranking de Centros de Costo
  // ================================================================
  const getRankingCC = async (limit = 5) => {
    try {
      setLoading(true);
      const response = await api.get(`/api/mutual/empresa/${orgId || 'aadc8505-fa4a-4749-aa9a-4406817cb670'}/cc-ranking?top_n=${limit}`);
      const data = response.data?.data || response.data;
      return Array.isArray(data) ? data : [];
    } catch (error) {
      console.error('Error en getRankingCC:', error);
      return [];
    } finally {
      setLoading(false);
    }
  };

  // ================================================================
  // Briefing Pre-Visita
  // ================================================================
  const getBriefingPreVisita = async (ccId) => {
    try {
      setLoading(true);
      const response = await api.get(`/api/mutual/empresa/${orgId || 'aadc8505-fa4a-4749-aa9a-4406817cb670'}/cc/${ccId}/briefing`);
      return response.data?.data || response.data;
    } catch (error) {
      console.error('Error en getBriefingPreVisita:', error);
      return null;
    } finally {
      setLoading(false);
    }
  };

  // ================================================================
  // Estado de Empresa
  // ================================================================
  const getEstadoEmpresa = async () => {
    try {
      setLoading(true);
      const response = await api.get(`/api/mutual/empresa/${orgId || 'aadc8505-fa4a-4749-aa9a-4406817cb670'}/estado`);
      return response.data?.data || response.data;
    } catch (error) {
      console.error('Error en getEstadoEmpresa:', error);
      return null;
    } finally {
      setLoading(false);
    }
  };

  // ================================================================
  // Proyección de Siniestralidad
  // ================================================================
  const getProyeccionSiniestralidad = async () => {
    try {
      setLoading(true);
      const response = await api.get(`/api/mutual/proyeccion/siniestralidad?org_id=${orgId || 'aadc8505-fa4a-4749-aa9a-4406817cb670'}`);
      return response.data?.data || response.data || { total_24m: 0, incremento: 0 };
    } catch (error) {
      console.error('Error en getProyeccionSiniestralidad:', error);
      return { total_24m: 0, incremento: 0 };
    } finally {
      setLoading(false);
    }
  };

  // ================================================================
  // ROI Preventivo
  // ================================================================
  const getROIPreventivo = async () => {
    try {
      setLoading(true);
      const response = await api.get(`/api/mutual/roi/preventivo?org_id=${orgId || 'aadc8505-fa4a-4749-aa9a-4406817cb670'}`);
      return response.data?.data || response.data || { roi: 0 };
    } catch (error) {
      console.error('Error en getROIPreventivo:', error);
      return { roi: 0 };
    } finally {
      setLoading(false);
    }
  };

  // ================================================================
  // Alertas Regulatorias
  // ================================================================
  const getAlertasRegulatorias = async () => {
    try {
      setLoading(true);
      const response = await api.get(`/api/mutual/alertas?org_id=${orgId || 'aadc8505-fa4a-4749-aa9a-4406817cb670'}`);
      const data = response.data?.data || response.data;
      return Array.isArray(data) ? data : [];
    } catch (error) {
      console.error('Error en getAlertasRegulatorias:', error);
      return [];
    } finally {
      setLoading(false);
    }
  };

  // ================================================================
  // Asignación de Recursos
  // ================================================================
  const getAsignacionRecursos = async () => {
    try {
      setLoading(true);
      const response = await api.get(`/api/mutual/asignacion/recursos?org_id=${orgId || 'aadc8505-fa4a-4749-aa9a-4406817cb670'}`);
      return response.data?.data || response.data || { visitas_prioritarias: 0, visitas_regulares: 0, monitoreo_remoto: 0 };
    } catch (error) {
      console.error('Error en getAsignacionRecursos:', error);
      return { visitas_prioritarias: 0, visitas_regulares: 0, monitoreo_remoto: 0 };
    } finally {
      setLoading(false);
    }
  };

  return {
    loading,
    getEstadoCompleto,
    getScoreCartera,
    getRankingEmpresas,
    getRankingCC,
    getBriefingPreVisita,
    getEstadoEmpresa,
    getProyeccionSiniestralidad,
    getROIPreventivo,
    getAlertasRegulatorias,
    getAsignacionRecursos
  };
};
