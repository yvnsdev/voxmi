import sqlite3, uuid
conn = sqlite3.connect('voxmi.db')
cursor = conn.cursor()

UMBRALES = {
    'CT': {'bajo': (0,1), 'medio': (2,4), 'alto': (5,12)},
    'EM': {'bajo': (0,1), 'medio': (2,5), 'alto': (6,12)},
    'DP': {'bajo': (0,1), 'medio': (2,5), 'alto': (6,12)},
    'RC': {'bajo': (0,4), 'medio': (5,9), 'alto': (10,32)},
    'CR': {'bajo': (0,2), 'medio': (3,5), 'alto': (6,12)},
    'QL': {'bajo': (0,2), 'medio': (3,7), 'alto': (8,16)},
    'CM': {'bajo': (0,0), 'medio': (1,4), 'alto': (5,16)},
    'IT': {'bajo': (0,2), 'medio': (3,5), 'alto': (6,12)},
    'TV': {'bajo': (0,2), 'medio': (3,5), 'alto': (6,12)},
    'CJ': {'bajo': (0,7), 'medio': (8,12), 'alto': (13,28)},
    'VU': {'bajo': (1,6), 'medio': (7,11), 'alto': (12,24)},
    'VA': {'bajo': (0,0), 'medio': (1,2), 'alto': (3,28)},
}
DIMS = ['CT','EM','DP','RC','CR','QL','CM','IT','TV','CJ','VU','VA']

def nivel(dim, puntaje):
    for n, (lo, hi) in UMBRALES[dim].items():
        if lo <= puntaje <= hi: return n
    return 'medio'

cursor.execute("SELECT id, ct_puntaje, em_puntaje, dp_puntaje, rc_puntaje, cr_puntaje, ql_puntaje, cm_puntaje, it_puntaje, tv_puntaje, cj_puntaje, vu_puntaje, va_puntaje FROM ceal_sm_respuesta")
rows = cursor.fetchall()
print(f"Actualizando niveles para {len(rows)} respuestas...")
for row in rows:
    ups = [f"{d.lower()}_nivel = ?" for d in DIMS]
    vals = [nivel(d, row[i+1]) for i, d in enumerate(DIMS)] + [row[0]]
    cursor.execute(f"UPDATE ceal_sm_respuesta SET {', '.join(ups)} WHERE id = ?", vals)
conn.commit()

cursor.execute("DELETE FROM ceal_sm_dimension_normativo")
for app_id in [r[0] for r in cursor.execute("SELECT id FROM ceal_sm_aplicacion").fetchall()]:
    for dim in DIMS:
        cursor.execute(f"SELECT COUNT(CASE WHEN {dim.lower()}_nivel='bajo' THEN 1 END), COUNT(CASE WHEN {dim.lower()}_nivel='medio' THEN 1 END), COUNT(CASE WHEN {dim.lower()}_nivel='alto' THEN 1 END), COUNT(*) FROM ceal_sm_respuesta WHERE aplicacion_id=?", (app_id,))
        r = cursor.fetchone()
        t = r[3] or 1
        cursor.execute("INSERT INTO ceal_sm_dimension_normativo (id,aplicacion_id,dimension,pct_riesgo_bajo,pct_riesgo_medio,pct_riesgo_alto,created_at) VALUES (?,?,?,?,?,?,?)",
            (str(uuid.uuid4()), app_id, dim, round(r[0]*100/t), round(r[1]*100/t), round(r[2]*100/t), '2026-05-01T00:00:00'))
    print(f"  App {app_id[:20]}... 12 dims")
conn.commit()
conn.close()
print("Listo")
