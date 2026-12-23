import {
  Document, Page, Text, View, StyleSheet, Font
} from '@react-pdf/renderer'
import { formatFechaCorta } from '@/lib/utils'

Font.register({
  family: 'Helvetica',
  fonts: [
    { src: 'https://fonts.gstatic.com/s/opensans/v18/mem8YaGs126MiZpBA-UFVZ0e.ttf', fontWeight: 'normal' },
    { src: 'https://fonts.gstatic.com/s/opensans/v18/mem5YaGs126MiZpBA-UN7rg-Ouhs.ttf', fontWeight: 'bold' },
  ]
})

const estilos = StyleSheet.create({
  page: {
    fontFamily: 'Helvetica',
    fontSize: 10,
    paddingTop: 40,
    paddingBottom: 50,
    paddingHorizontal: 50,
    color: '#1f2937',
  },
  portada: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  portadaTitulo: {
    fontSize: 24,
    fontFamily: 'Helvetica-Bold',
    color: '#1D4ED8',
    marginBottom: 8,
  },
  portadaSubtitulo: {
    fontSize: 14,
    color: '#6b7280',
    marginBottom: 40,
  },
  portadaDato: {
    fontSize: 11,
    color: '#374151',
    marginBottom: 6,
  },
  portadaHash: {
    marginTop: 40,
    padding: 12,
    backgroundColor: '#f9fafb',
    borderRadius: 4,
  },
  portadaHashLabel: {
    fontSize: 8,
    color: '#9ca3af',
    marginBottom: 4,
  },
  portadaHashValor: {
    fontSize: 8,
    fontFamily: 'Helvetica',
    color: '#6b7280',
  },
  seccionTitulo: {
    fontSize: 13,
    fontFamily: 'Helvetica-Bold',
    color: '#1D4ED8',
    marginBottom: 12,
    marginTop: 20,
    paddingBottom: 6,
    borderBottomWidth: 1,
    borderBottomColor: '#e5e7eb',
  },
  resumenCaja: {
    padding: 12,
    backgroundColor: '#f0fdf4',
    borderRadius: 6,
    marginBottom: 16,
    borderWidth: 1,
    borderColor: '#bbf7d0',
  },
  resumenEstado: {
    fontSize: 14,
    fontFamily: 'Helvetica-Bold',
    color: '#16a34a',
    marginBottom: 4,
  },
  resumenPorcentaje: {
    fontSize: 11,
    color: '#374151',
  },
  eventoFila: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    paddingVertical: 6,
    borderBottomWidth: 0.5,
    borderBottomColor: '#f3f4f6',
    gap: 8,
  },
  eventoPunto: {
    width: 6,
    height: 6,
    borderRadius: 3,
    backgroundColor: '#2563EB',
    marginTop: 3,
    flexShrink: 0,
  },
  eventoContenido: {
    flex: 1,
  },
  eventoDescripcion: {
    fontSize: 10,
    color: '#1f2937',
    marginBottom: 2,
  },
  eventoMeta: {
    fontSize: 8,
    color: '#9ca3af',
  },
  eventoEstado: {
    fontSize: 9,
    color: '#6b7280',
    flexShrink: 0,
  },
  piePagina: {
    position: 'absolute',
    bottom: 20,
    left: 50,
    right: 50,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    borderTopWidth: 0.5,
    borderTopColor: '#e5e7eb',
    paddingTop: 8,
  },
  piePaginaTexto: {
    fontSize: 7,
    color: '#9ca3af',
  },
  advertencia: {
    padding: 8,
    backgroundColor: '#fef3c7',
    borderRadius: 4,
    marginBottom: 12,
  },
  advertenciaTexto: {
    fontSize: 8,
    color: '#92400e',
  },
})

const colorEstado = {
  cumplido: '#16a34a',
  pendiente: '#d97706',
  vencido:  '#dc2626',
  parcial:  '#d97706',
}

const colorCategoria = {
  'Proceso de vigilancia':  '#1D4ED8',
  'Comité':                 '#7c3aed',
  'Diagnóstico CEAL-SM':    '#0891b2',
  'Análisis participativo': '#4f46e5',
  'Medidas':                '#d97706',
  'Hitos normativos':       '#dc2626',
}

function PiePagina({ datos, usuario, numero }) {
  return (
    <View style={estilos.piePagina} fixed>
      <Text style={estilos.piePaginaTexto}>
        VoxMi — Expediente de cumplimiento normativo · {datos?.organizacion?.razon_social}
      </Text>
      <Text style={estilos.piePaginaTexto}>Página {numero}</Text>
    </View>
  )
}

export function ExpedienteDocument({ datos, secciones, usuario }) {
  if (!datos) return null

  const org = datos.organizacion || {}
  const resumen = datos.resumen_cumplimiento || {}
  const linea = datos.linea_tiempo || []
  const ahora = new Date().toISOString()

  const MAPA_SECCIONES = {
    ceal:   'Diagnóstico CEAL-SM',
    comite: 'Comité',
    medidas: 'Medidas',
    grupos: 'Análisis participativo',
    hitos:  'Hitos normativos',
  }

  const categoriasFiltradas = Object.entries(secciones)
    .filter(([key, activa]) => activa && key !== 'seguimiento' && MAPA_SECCIONES[key])
    .map(([key]) => MAPA_SECCIONES[key])

  const lineaFiltrada = linea.filter(e => categoriasFiltradas.includes(e.categoria))

  const estadoLabel = {
    CUMPLE:   'La organización está al día con sus obligaciones normativas',
    PARCIAL:  'La organización tiene obligaciones pendientes',
    INCUMPLE: 'La organización presenta incumplimientos normativos',
  }

  return (
    <Document title={`Expediente VoxMi — ${org.razon_social}`} author="VoxMi">
      <Page size="A4" style={estilos.page}>
        <View style={estilos.portada}>
          <Text style={estilos.portadaTitulo}>VoxMi</Text>
          <Text style={estilos.portadaSubtitulo}>
            Expediente de cumplimiento normativo en riesgo psicosocial
          </Text>

          <Text style={estilos.portadaDato}>Organización: {org.razon_social}</Text>
          <Text style={estilos.portadaDato}>RUT: {org.rut}</Text>
          <Text style={estilos.portadaDato}>Sector: {org.rubro}</Text>
          <Text style={estilos.portadaDato}>
            Período: {formatFechaCorta(datos.periodo?.inicio)} — {formatFechaCorta(datos.periodo?.fin)}
          </Text>
          <Text style={estilos.portadaDato}>
            Generado: {formatFechaCorta(ahora)} por {datos.usuario_generador || usuario?.email}
          </Text>
          <Text style={estilos.portadaDato}>
            Normativa de referencia: Protocolo MINSAL 2022 · Manual SUSESO CEAL-SM · Ley 21.643
          </Text>

          {datos.hash_integridad && (
            <View style={estilos.portadaHash}>
              <Text style={estilos.portadaHashLabel}>Hash de integridad SHA-256</Text>
              <Text style={estilos.portadaHashValor}>{datos.hash_integridad}</Text>
              <Text style={[estilos.portadaHashLabel, { marginTop: 4 }]}>
                Este código permite verificar que el documento no ha sido modificado.
              </Text>
            </View>
          )}
        </View>
        <PiePagina datos={datos} usuario={usuario} numero={1} />
      </Page>

      <Page size="A4" style={estilos.page}>
        <Text style={estilos.seccionTitulo}>Resumen de cumplimiento</Text>

        <View style={[
          estilos.resumenCaja,
          resumen.estado === 'INCUMPLE' && { backgroundColor: '#fef2f2', borderColor: '#fca5a5' },
          resumen.estado === 'PARCIAL'  && { backgroundColor: '#fffbeb', borderColor: '#fde68a' },
        ]}>
          <Text style={[
            estilos.resumenEstado,
            resumen.estado === 'INCUMPLE' && { color: '#dc2626' },
            resumen.estado === 'PARCIAL'  && { color: '#d97706' },
          ]}>
            {resumen.estado} — {resumen.porcentaje}%
          </Text>
          <Text style={estilos.resumenPorcentaje}>{estadoLabel[resumen.estado]}</Text>
          <Text style={estilos.resumenPorcentaje}>
            {resumen.cumplidos} de {resumen.total} hitos cumplidos
            {resumen.vencidos > 0 ? ` · ${resumen.vencidos} hitos vencidos` : ''}
          </Text>
        </View>

        <Text style={estilos.seccionTitulo}>
          Registro cronológico ({lineaFiltrada.length} eventos)
        </Text>

        {lineaFiltrada.map((evento, i) => (
          <View key={i} style={estilos.eventoFila}>
            <View style={[estilos.eventoPunto, { backgroundColor: colorCategoria[evento.categoria] || '#2563EB' }]} />
            <View style={estilos.eventoContenido}>
              <Text style={estilos.eventoDescripcion}>{evento.descripcion}</Text>
              <Text style={estilos.eventoMeta}>
                {formatFechaCorta(evento.fecha)} · {evento.actor_responsable}
                {evento.normativa_referencia ? ` · ${evento.normativa_referencia}` : ''}
                {evento.tiene_evidencia ? ' · Con evidencia' : ''}
              </Text>
            </View>
            <Text style={[estilos.eventoEstado, { color: colorEstado[evento.estado] || '#6b7280' }]}>
              {evento.estado}
            </Text>
          </View>
        ))}

        <PiePagina datos={datos} usuario={usuario} numero={2} />
      </Page>

      {secciones.seguimiento && datos.anexo_seguimiento?.length > 0 && (
        <Page size="A4" style={estilos.page}>
          <View style={estilos.advertencia}>
            <Text style={estilos.advertenciaTexto}>
              ANEXO — Evidencia de monitoreo voluntario continuo.
              Las encuestas de seguimiento son una herramienta complementaria
              al proceso normativo obligatorio. No forman parte de las
              obligaciones del Protocolo MINSAL 2022.
            </Text>
          </View>

          <Text style={estilos.seccionTitulo}>Encuestas de seguimiento — Resumen</Text>

          {datos.anexo_seguimiento.map((item, i) => (
            <View key={i} style={estilos.eventoFila}>
              <View style={[estilos.eventoPunto, { backgroundColor: '#0891b2' }]} />
              <View style={estilos.eventoContenido}>
                <Text style={estilos.eventoDescripcion}>
                  {item.dimension} — Promedio: {item.promedio?.toFixed(2)}
                </Text>
                <Text style={estilos.eventoMeta}>
                  {item.mes}/{item.año} · {item.n_respuestas} respuestas
                </Text>
              </View>
            </View>
          ))}

          <PiePagina datos={datos} usuario={usuario} numero={3} />
        </Page>
      )}
    </Document>
  )
}