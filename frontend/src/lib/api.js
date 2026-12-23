import axios from 'axios'
import { useAuthStore } from './store'

const API_URL = import.meta.env.VITE_API_URL || ''

const api = axios.create({
  baseURL: API_URL,
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
})

// Interceptor para agregar token
api.interceptors.request.use(
  (config) => {
    const token = useAuthStore.getState().accessToken
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Interceptor para manejar 401
let isRefreshing = false
let failedQueue = []

const processQueue = (error, token = null) => {
  failedQueue.forEach(prom => {
    if (error) prom.reject(error)
    else prom.resolve(token)
  })
  failedQueue = []
}

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config

    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject })
        }).then(token => {
          originalRequest.headers.Authorization = `Bearer ${token}`
          return api(originalRequest)
        }).catch(err => Promise.reject(err))
      }

      originalRequest._retry = true
      isRefreshing = true

      const refreshToken = useAuthStore.getState().refreshToken

      if (!refreshToken) {
        useAuthStore.getState().logout()
        window.location.href = '/login'
        return Promise.reject(error)
      }

      try {
        const response = await axios.post(`${API_URL}/auth/refresh`, { refresh_token: refreshToken })
        const refreshData = response?.data?.data ?? response?.data
        const newAccessToken = refreshData?.access_token
        if (!newAccessToken) {
          throw new Error('No se pudo refrescar la sesión')
        }

        useAuthStore.getState().setTokens(newAccessToken, refreshData.refresh_token || refreshToken, refreshData.expires_in || 3600)
        api.defaults.headers.common.Authorization = `Bearer ${newAccessToken}`
        processQueue(null, newAccessToken)

        originalRequest.headers.Authorization = `Bearer ${newAccessToken}`
        return api(originalRequest)
      } catch (refreshError) {
        processQueue(refreshError, null)
        useAuthStore.getState().logout()
        window.location.href = '/login'
        return Promise.reject(refreshError)
      } finally {
        isRefreshing = false
      }
    }

    return Promise.reject(error)
  }
)

// Auth
export const authAPI = {
  login: (email, password) => api.post('/auth/login', { email, password }),
  refresh: (refreshToken) => api.post('/auth/refresh', { refresh_token: refreshToken }),
  logout: () => api.post('/auth/logout'),
  meConfig: () => api.get('/auth/me/config'),
}

// OAL
export const oalAPI = {
  consolidado: (params) => api.get('/reportes/oal/consolidado', { params }),
  alertas: () => api.get('/reportes/oal/alertas'),
}

// Ciclo
export const cicloAPI = {
  estado: (orgId) => api.get(`/gestion/ciclo/estado/${orgId}`),
}

// CEAL-SM
export const cealAPI = {
  resultados: (orgId) => api.get(`/ceal-sm/resultados/${orgId}`),
  cargar: (orgId, formData) => api.post('/ceal-sm/cargar', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
}

// Medidas
export const medidasAPI = {
  listar: (orgId) => api.get('/gestion/medidas', { params: { organizacion_id: orgId } }),
  diagnosticoAcciones: (orgId) => api.get(`/gestion/diagnostico-acciones/${orgId}`),
  verificar: (medidaId, data) => api.put(`/gestion/medidas/${medidaId}/verificar`, data),
  evidencia: (medidaId, plazo) => api.get(`/gestion/medidas/${medidaId}/evidencia/${plazo}`),
  prescribir: (data) => api.post('/gestion/medidas/prescribir', data),
  impacto: (medidaId) => api.get(`/gestion/medidas/${medidaId}/impacto`),
}

// Comité
export const comiteAPI = {
  estado: (orgId) => api.get('/gestion/comite', { params: { organizacion_id: orgId } }),
  dashboardComite: (orgId) => api.get(`/comite/dashboard/${orgId}`),
  registrarActa: (data) => api.post('/gestion/comite/acta', data),
  registrarObservacion: (medidaId, data) => api.post(`/gestion/medidas/${medidaId}/observacion`, data),
  observaciones: (medidaId) => api.get(`/gestion/medidas/${medidaId}/observaciones`),
}

// Cumplimiento
export const cumplimientoAPI = {
  resumen: (orgId) => api.get(`/organizaciones/${orgId}/cumplimiento`),
  expediente: (orgId, params) => api.get(`/reportes/expediente/${orgId}`, { params }),
  trazabilidad: (orgId) => api.get(`/reportes/trazabilidad/${orgId}`),
}

// Monitoreo
export const monitoreoAPI = {
  getProyeccionRiesgo: (orgId) => api.get(`/simulacion/proyeccion/${orgId}`),
  evolucion24m: (orgId) => api.get(`/simulacion/evolucion/${orgId}`),
  resultadosEncuesta: (orgId) => api.get(`/encuestas/resultados/${orgId}`),
  ejecutarSimulacion: (orgId, params) =>
    api.post('/simulacion/ejecutar', { organizacion_id: orgId, ...params }),
  diagnosticoUnidades: (orgId) => api.get(`/diagnostico/unidades/${orgId}`),
  timeline: (orgId) => api.get(`/gestion/timeline/${orgId}`),
  proyeccionContrafactica: (orgId, factores, centroId = null, meses = 24) =>
    api.post(`/simulacion/proyeccion/${orgId}`, { centro_id: centroId, factores, meses }),
}

// Diagnóstico
export const diagnosticoAPI = {
  unidades: (orgId) => api.get(`/diagnostico/unidades/${orgId}`),
}

// ABM - Trabajadores
export const trabajadoresAPI = {
  listar: (organizacionId, page = 1, size = 50) =>
    api.get('/trabajadores/', { params: { organizacion_id: organizacionId, page, size } }),
  obtener: (id) => api.get(`/trabajadores/${id}`),
  crear: (data) => api.post('/trabajadores/', data),
  actualizar: (id, data) => api.put(`/trabajadores/${id}`, data),
  eliminar: (id) => api.delete(`/trabajadores/${id}`),
}

// ABM - Centros de Costo
export const centrosCostoAPI = {
  listar: (organizacionId, page = 1, size = 50) =>
    api.get('/centros-costo/', { params: { organizacion_id: organizacionId, page, size } }),
  obtener: (id) => api.get(`/centros-costo/${id}`),
  crear: (data) => api.post('/centros-costo/', data),
  actualizar: (id, data) => api.put(`/centros-costo/${id}`, data),
  eliminar: (id) => api.delete(`/centros-costo/${id}`),
}

// Micropulsos (trabajador)
export const micropulsosAPI = {
  misEncuestas: () => api.get('/micropulsos/mis-encuestas'),
  getPreguntas: (token) => api.get(`/micropulsos/preguntas/${token}`),
  responder: (token, respuestas) => api.post(`/micropulsos/responder/${token}`, respuestas),
}

export default api
