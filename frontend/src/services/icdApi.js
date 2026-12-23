// frontend/src/services/icdApi.js

const API_BASE_URL = '/api/v1';

// Obtener token del localStorage
const getToken = () => {
  const auth = localStorage.getItem('voxmi-auth');
  if (auth) {
    try {
      const parsed = JSON.parse(auth);
      return parsed.state?.accessToken || null;
    } catch (e) {
      return null;
    }
  }
  return null;
};

// Headers con autenticación
const getHeaders = () => ({
  'Content-Type': 'application/json',
  'Authorization': `Bearer ${getToken()}`
});

export const icdApi = {
  // Obtener resumen ICD por organización
  getResumen: async (organizacionId) => {
    const response = await fetch(`${API_BASE_URL}/icd/resumen/${organizacionId}`, {
      headers: getHeaders()
    });
    return response.json();
  },
  
  // Obtener alertas activas
  getAlertas: async (organizacionId) => {
    const response = await fetch(`${API_BASE_URL}/icd/alertas/${organizacionId}`, {
      headers: getHeaders()
    });
    return response.json();
  },
  
  // Resolver una alerta
  resolverAlerta: async (alertaId) => {
    const response = await fetch(`${API_BASE_URL}/icd/alertas/resolver/${alertaId}`, {
      method: 'POST',
      headers: getHeaders()
    });
    return response.json();
  },
  
  // Calcular ICD para una aplicación (admin)
  calcularICD: async (aplicacionId) => {
    const response = await fetch(`${API_BASE_URL}/icd/calcular/${aplicacionId}`, {
      method: 'POST',
      headers: getHeaders()
    });
    return response.json();
  }
};