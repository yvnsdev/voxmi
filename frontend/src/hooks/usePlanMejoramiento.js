// frontend/src/hooks/usePlanMejoramiento.js
import { useState, useEffect, useCallback } from 'react';
import * as api from '../services/planMejoramientoApi';

export const usePlanMejoramiento = () => {
  const [planes, setPlanes] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [resumen, setResumen] = useState({});

  // Listar planes
  const listarPlanes = useCallback(async (filtros = {}) => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.listarPlanes(filtros);
      if (response.success) {
        setPlanes(response.data || []);
        return response.data;
      } else {
        setError(response.message || 'Error al listar planes');
        return [];
      }
    } catch (err) {
      setError(err.message || 'Error de conexión');
      return [];
    } finally {
      setLoading(false);
    }
  }, []);

  // Obtener plan completo
  const obtenerPlan = useCallback(async (id, completo = true) => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.obtenerPlan(id, completo);
      if (response.success) {
        return response.data;
      } else {
        setError(response.message || 'Error al obtener plan');
        return null;
      }
    } catch (err) {
      setError(err.message || 'Error de conexión');
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  // Crear plan
  const crearPlan = useCallback(async (data) => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.crearPlan(data);
      if (response.success) {
        await listarPlanes();
        return response.data;
      } else {
        setError(response.message || 'Error al crear plan');
        return null;
      }
    } catch (err) {
      setError(err.message || 'Error de conexión');
      return null;
    } finally {
      setLoading(false);
    }
  }, [listarPlanes]);

  // Actualizar plan
  const actualizarPlan = useCallback(async (id, data) => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.actualizarPlan(id, data);
      if (response.success) {
        await listarPlanes();
        return response.data;
      } else {
        setError(response.message || 'Error al actualizar plan');
        return null;
      }
    } catch (err) {
      setError(err.message || 'Error de conexión');
      return null;
    } finally {
      setLoading(false);
    }
  }, [listarPlanes]);

  // Cambiar estado
  const cambiarEstado = useCallback(async (id, nuevoEstado) => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.cambiarEstadoPlan(id, nuevoEstado);
      if (response.success) {
        await listarPlanes();
        return response.data;
      } else {
        setError(response.message || 'Error al cambiar estado');
        return null;
      }
    } catch (err) {
      setError(err.message || 'Error de conexión');
      return null;
    } finally {
      setLoading(false);
    }
  }, [listarPlanes]);

  // Eliminar plan
  const eliminarPlan = useCallback(async (id) => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.eliminarPlan(id);
      if (response.success) {
        await listarPlanes();
        return true;
      } else {
        setError(response.message || 'Error al eliminar plan');
        return false;
      }
    } catch (err) {
      setError(err.message || 'Error de conexión');
      return false;
    } finally {
      setLoading(false);
    }
  }, [listarPlanes]);

  // Obtener resumen de estados
  const obtenerResumen = useCallback(async () => {
    try {
      const response = await api.resumenEstados();
      if (response.success) {
        setResumen(response.data || {});
        return response.data;
      }
      return {};
    } catch (err) {
      return {};
    }
  }, []);

  // Cargar resumen al inicio
  useEffect(() => {
    obtenerResumen();
  }, [obtenerResumen]);

  return {
    // Estado
    planes,
    loading,
    error,
    resumen,
    // Métodos
    listarPlanes,
    obtenerPlan,
    crearPlan,
    actualizarPlan,
    cambiarEstado,
    eliminarPlan,
    obtenerResumen,
    // Helpers
    reload: () => listarPlanes()
  };
};