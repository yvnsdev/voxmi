"""
Script de prueba resumido para Módulo Mutual - Tres niveles
"""
import sys
import codecs
sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())
sys.path.insert(0, 'backend')

from app.core.abm.mutual import (
    GerenteGeneralService,
    JefeAreaService,
    PrevencionistaService
)

print('=' * 60)
print('MÓDULO MUTUAL - RESUMEN EJECUTIVO')
print('=' * 60)

# ============================================================
# NIVEL 1 - GERENTE GENERAL
# ============================================================
print('\n📊 NIVEL 1: GERENTE GENERAL (Estratégico)')
print('-' * 40)

gerente = GerenteGeneralService()

# Score de cartera
score = gerente.score_cartera()
print(f'  Score cartera: {score["score_promedio"]:.2f}')
print(f'  Distribución: C:{score["distribucion"]["critico"]} | A:{score["distribucion"]["alto"]} | M:{score["distribucion"]["medio"]} | B:{score["distribucion"]["bajo"]}')

# Top 3 empresas
ranking = gerente.ranking_empresas(top_n=3)
print('  Top 3 empresas:')
for r in ranking:
    print(f'    - {r["nombre"][:20]}: IGR={r["igr"]:.3f} ({r["tendencia"]})')

# Proyección
proy = gerente.proyeccion_siniestralidad()
print(f'  Proyección 24m: {proy["total_24m"]:.1f} (Δ {proy["incremento"]:.0f}%)')

# ROI
roi = gerente.roi_preventivo()
print(f'  ROI preventivo: {roi["roi"]:.0f}%')

# Recomendación estratégica
mapa = gerente.mapa_estrategico()
print(f'  Recomendación: {mapa["recomendacion"]}')

# ============================================================
# NIVEL 2 - JEFE DE ÁREA
# ============================================================
print('\n📋 NIVEL 2: JEFE DE ÁREA (Táctico)')
print('-' * 40)

jefe = JefeAreaService()

# Alertas
alertas = jefe.alertas_regulatorias()
print(f'  Alertas activas: {len(alertas)}')
if alertas:
    print(f'    - {alertas[0]["nombre"][:20]}: {alertas[0]["nivel"]} (score={alertas[0]["score"]:.2f})')

# Asignación
asignacion = jefe.asignacion_recursos()
print(f'  Visitas prioritarias: {asignacion["visitas_prioritarias"]}')
print(f'  Visitas regulares: {asignacion["visitas_regulares"]}')
print(f'  Recomendación: {asignacion["recomendacion"][:50]}...')

# ============================================================
# NIVEL 3 - PREVENCIONISTA
# ============================================================
print('\n🔧 NIVEL 3: PREVENCIONISTA (Operativo)')
print('-' * 40)

prevencionista = PrevencionistaService()

# Ranking CC (simulado con org_id fijo)
org_id = 'aadc8505-fa4a-4749-aa9a-4406817cb670'
ranking_cc = prevencionista.ranking_cc(org_id, top_n=3)
print(f'  Top 3 CC en riesgo:')
for r in ranking_cc:
    print(f'    - {r["nombre"][:15]}: IGR={r["igr"]:.3f} | Score={r["score_riesgo"]:.2f}')

# Briefing de ejemplo
if ranking_cc:
    briefing = prevencionista.briefing_pre_visita(ranking_cc[0]['centro_id'], org_id)
    print(f'  Briefing para {briefing["cc_id"][:8]}...:')
    print(f'    - IGR: {briefing["igr"]:.3f}')
    print(f'    - Dimensiones críticas: {len(briefing["dimensiones_criticas"])}')
    if briefing["dimensiones_criticas"]:
        print(f'    - Recomendación: {briefing["recomendacion"][:60]}...')

# ============================================================
# RESUMEN FINAL
# ============================================================
print('\n' + '=' * 60)
print('✅ RESUMEN EJECUTIVO COMPLETADO')
print('=' * 60)
print('  Nivel 1 (Gerente): Estratégico - Cartera y ROI')
print('  Nivel 2 (Jefe): Táctico - Alertas y asignación')
print('  Nivel 3 (Prevencionista): Operativo - CC y briefing')
print('=' * 60)