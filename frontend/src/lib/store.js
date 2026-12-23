import { create } from 'zustand'
import { persist, createJSONStorage } from 'zustand/middleware'

export const useAuthStore = create(
  persist(
    (set, get) => ({
      // Estado de tokens
      accessToken: null,
      refreshToken: null,
      tokenExpiry: null,

      // Estado ABM
      trabajadores: [],
      centrosCosto: [],
      cargandoTrabajadores: false,
      cargandoCentros: false,

      // Acciones ABM
      setTrabajadores: (trabajadores) => set({ trabajadores }),
      setCentrosCosto: (centros) => set({ centrosCosto }),
      setCargandoTrabajadores: (loading) => set({ cargandoTrabajadores: loading }),
      setCargandoCentros: (loading) => set({ cargandoCentros: loading }),

      // Configuración del usuario (desde /auth/me/config)
      usuario: null,
      contexto: null,
      permisos: null,
      perfilEmpresa: null,
      resumenPortfolio: null,

      // Estado de UI
      isAuthenticated: false,
      isLoading: false,

      // Acciones
      setTokens: (accessToken, refreshToken, expiresIn) => {
        const expiry = Date.now() + (expiresIn * 1000)
        set({ accessToken, refreshToken, tokenExpiry: expiry })
      },

      setAccessToken: (accessToken) => set({ accessToken }),

      setConfig: (config) => set({
        usuario: config.usuario,
        contexto: config.contexto,
        permisos: config.permisos,
        perfilEmpresa: config.perfil_empresa || null,
        resumenPortfolio: config.resumen_portfolio || null,
        isAuthenticated: true,
      }),

      logout: () => set({
        accessToken: null,
        refreshToken: null,
        tokenExpiry: null,
        usuario: null,
        contexto: null,
        permisos: null,
        perfilEmpresa: null,
        resumenPortfolio: null,
        isAuthenticated: false,
      }),

      // Helpers de contexto
      isOAL: () => get().contexto?.tipo === 'oal',
      isEmpresa: () => get().contexto?.tipo === 'empresa',
      getOrgId: () => get().contexto?.organizacion_id,
      getOALId: () => get().contexto?.oal_id,

      // Helpers de permisos
      puedeVerProyeccion: () => get().permisos?.puede_ver_proyeccion ?? false,
      puedePrescribir: () => get().permisos?.puede_prescribir_medidas ?? false,
      puedeExportar: () => get().permisos?.puede_exportar_expediente ?? false,
      puedeCargarCEAL: () => get().permisos?.puede_cargar_ceal ?? false,
      esComite: () => get().usuario?.rol === 'comite_aplicacion',
    }),
    {
      name: 'voxmi-auth',
      storage: createJSONStorage(() => localStorage),
      partialize: (state) => ({
        accessToken: state.accessToken,
        refreshToken: state.refreshToken,
        tokenExpiry: state.tokenExpiry,
        usuario: state.usuario,
        contexto: state.contexto,
        permisos: state.permisos,
        perfilEmpresa: state.perfilEmpresa,
        resumenPortfolio: state.resumenPortfolio,
        isAuthenticated: state.isAuthenticated,
      })
    }
  )
)

export const useUIStore = create((set) => ({
  sidebarAbierto: true,
  toggleSidebar: () => set((state) => ({ sidebarAbierto: !state.sidebarAbierto })),
  orgSeleccionadaOAL: null,
  setOrgSeleccionadaOAL: (org) => set({ orgSeleccionadaOAL: org }),
}))