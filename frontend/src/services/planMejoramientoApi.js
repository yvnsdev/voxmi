// frontend/src/services/planMejoramientoApi.js
import api from '../lib/api';

const API_URL = '/api/plan-mejoramiento';

// ============================================================
// PLAN PRINCIPAL
// ============================================================

export const listarPlanes = async (params = {}) => {
  const response = await api.get(`${API_URL}/`, { params });
  return response.data;
};

export const obtenerPlan = async (id, completo = false) => {
  const response = await api.get(`${API_URL}/${id}`, {
    params: { completo }
  });
  return response.data;
};

export const crearPlan = async (data) => {
  const response = await api.post(`${API_URL}/`, data);
  return response.data;
};

export const actualizarPlan = async (id, data) => {
  const response = await api.put(`${API_URL}/${id}`, data);
  return response.data;
};

export const eliminarPlan = async (id) => {
  const response = await api.delete(`${API_URL}/${id}`);
  return response.data;
};

export const cambiarEstadoPlan = async (id, nuevoEstado) => {
  const response = await api.post(`${API_URL}/${id}/estado`, { nuevo_estado: nuevoEstado });
  return response.data;
};

// ============================================================
// DIMENSIONES
// ============================================================

export const agregarDimension = async (planId, data) => {
  const response = await api.post(`${API_URL}/${planId}/dimensiones`, data);
  return response.data;
};

export const listarDimensiones = async (planId) => {
  const response = await api.get(`${API_URL}/${planId}/dimensiones`);
  return response.data;
};

// ============================================================
// MEDIDAS
// ============================================================

export const agregarMedida = async (planId, data) => {
  const response = await api.post(`${API_URL}/${planId}/medidas`, data);
  return response.data;
};

export const listarMedidas = async (planId) => {
  const response = await api.get(`${API_URL}/${planId}/medidas`);
  return response.data;
};

export const actualizarMedida = async (medidaId, data) => {
  const response = await api.put(`${API_URL}/medidas/${medidaId}`, data);
  return response.data;
};

// ============================================================
// GRUPOS DE DISCUSIÓN
// ============================================================

export const agregarGrupoDiscusion = async (planId, data) => {
  const response = await api.post(`${API_URL}/${planId}/grupos-discusion`, data);
  return response.data;
};

export const listarGruposDiscusion = async (planId) => {
  const response = await api.get(`${API_URL}/${planId}/grupos-discusion`);
  return response.data;
};

// ============================================================
// DIFUSIÓN
// ============================================================

export const agregarDifusion = async (planId, data) => {
  const response = await api.post(`${API_URL}/${planId}/difusiones`, data);
  return response.data;
};

export const listarDifusiones = async (planId) => {
  const response = await api.get(`${API_URL}/${planId}/difusiones`);
  return response.data;
};

// ============================================================
// AUTOMATIZACIÓN
// ============================================================

export const importarCEAL = async (planId) => {
  const response = await api.post(`${API_URL}/${planId}/importar-ceal`);
  return response.data;
};

export const vincularMedidas = async (planId) => {
  const response = await api.post(`${API_URL}/${planId}/vincular-medidas`);
  return response.data;
};

// ============================================================
// RESÚMENES
// ============================================================

export const resumenEstados = async () => {
  const response = await api.get(`${API_URL}/resumen/estados`);
  return response.data;
};