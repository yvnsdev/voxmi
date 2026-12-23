"""
engine_registry.py — Registry singleton de SimulationEngine
VoxMi / Framework DYNOR
[EVIDENCIA DIRECTA] 2026-07-08
Protocolo ODD 2020

Responsabilidades:
  1. Una instancia de SimulationEngine por organización activa
  2. Persistencia de estado entre sesiones (Opción A — CEO aprobado)
  3. Reconstrucción desde DB al reabrir sesión
  4. Cleanup de engines inactivos (job scheduler)
"""

import json
import logging
import sqlite3
from app.core.db import connect
import threading
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, Optional, Any

logger = logging.getLogger(__name__)

# ── Importación diferida para evitar ciclos ──────────
def _get_engine_class():
    from app.core.abm.swarm.engine import SimulationEngine
    return SimulationEngine

def _get_db_path():
    import os
    return os.getenv("VOXMI_DB_PATH", "voxmi.db")


@dataclass
class EngineSession:
    """Sesión activa de simulación por organización."""
    engine:       Any        # SimulationEngine
    org_id:       str
    simulacion_id: str
    seed:         int
    created_at:   datetime = field(
        default_factory=datetime.now)
    last_used:    datetime = field(
        default_factory=datetime.now)


class EngineRegistry:
    """
    Registry thread-safe de SimulationEngine activos.
    Persistencia en agente_estado_simulacion + simulacion.
    """

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._sessions: Dict[
                        str, EngineSession] = {}
                    cls._instance._session_lock = \
                        threading.Lock()
        return cls._instance

    # ── API pública ──────────────────────────────────

    def get_or_create(
        self,
        org_id: str,
        seed: int = 42
    ) -> Any:
        """
        Retorna engine activo para la org.
        Si no está en memoria, intenta reconstruir desde DB.
        Si no hay estado en DB, crea uno nuevo.
        """
        with self._session_lock:
            # 1. En memoria
            if org_id in self._sessions:
                session = self._sessions[org_id]
                session.last_used = datetime.now()
                logger.debug(
                    f"[REGISTRY] Engine en memoria: {org_id[:8]}")
                return session.engine

            # 2. Reconstruir desde DB
            engine = self._reconstruir_desde_db(org_id, seed)
            if engine:
                return engine

            # 3. Crear nuevo
            return self._crear_nuevo(org_id, seed)

    def get(self, org_id: str) -> Optional[Any]:
        """Retorna engine si está activo, None si no."""
        with self._session_lock:
            session = self._sessions.get(org_id)
            if session:
                session.last_used = datetime.now()
                return session.engine
        return None

    def persist_tick(
        self,
        org_id: str,
        engine: Any
    ) -> bool:
        """
        Persiste snapshot de todos los agentes tras tick.
        Guarda en agente_estado_simulacion.
        """
        session = self._sessions.get(org_id)
        if not session:
            return False

        try:
            conn = connect(_get_db_path())
            cur = conn.cursor()

            import uuid
            rows = []
            for agente in engine.agentes:
                igr = float(
                    0.65 * agente.irc + 0.35 * agente.ira)
                rows.append((
                    str(uuid.uuid4()),
                    session.simulacion_id,
                    engine.mes_actual,
                    agente.id,
                    agente.centro_id,
                    getattr(agente, 'pos_x', 0.0),
                    getattr(agente, 'pos_y', 0.0),
                    getattr(agente, 'estado_r5', 'R1_NORMAL'),
                    float(agente.irc),
                    float(agente.ira),
                    igr,
                    float(agente.iep),
                    getattr(agente, 'estado_r5', 'R1_NORMAL'),
                    getattr(agente, 'tendencia', 'ESTABLE'),
                    json.dumps(
                        getattr(agente, 'hist_igr', [])),
                    json.dumps(
                        getattr(agente, 'dims_micropulso',
                                {})),
                    datetime.now().isoformat()
                ))

            cur.executemany("""
                INSERT INTO agente_estado_simulacion
                (id, simulacion_id, mes, agente_id,
                 centro_costo_id, pos_x, pos_y,
                 estado_salud_mental,
                 irc, ira, igr, iep, estado_r5,
                 tendencia, hist_igr_json, dims_mp_json,
                 created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """, rows)

            # Actualizar mes en simulacion
            cur.execute("""
                UPDATE simulacion
                SET meses_simulados = ?,
                    igr_promedio_final = ?,
                    iep_promedio_final = ?
                WHERE id = ?
            """, (
                engine.mes_actual,
                float(sum(
                    0.65*a.irc+0.35*a.ira
                    for a in engine.agentes
                ) / max(1, len(engine.agentes))),
                float(sum(
                    a.iep for a in engine.agentes
                ) / max(1, len(engine.agentes))),
                session.simulacion_id
            ))

            conn.commit()
            conn.close()
            logger.info(
                f"[REGISTRY] Tick {engine.mes_actual} "
                f"persistido: {len(rows)} agentes")
            return True

        except Exception as e:
            logger.error(
                f"[REGISTRY] Error persistiendo tick: {e}")
            return False

    def release(self, org_id: str) -> None:
        """Libera engine de memoria (usuario cierra sesión)."""
        with self._session_lock:
            if org_id in self._sessions:
                del self._sessions[org_id]
                logger.info(
                    f"[REGISTRY] Engine liberado: "
                    f"{org_id[:8]}")

    def cleanup_inactive(
        self,
        max_minutes: int = 30
    ) -> int:
        """
        Elimina engines inactivos.
        Llamado por job scheduler.
        """
        cutoff = datetime.now() - timedelta(
            minutes=max_minutes)
        eliminados = []
        with self._session_lock:
            for org_id, session in list(
                    self._sessions.items()):
                if session.last_used < cutoff:
                    eliminados.append(org_id)
            for org_id in eliminados:
                del self._sessions[org_id]

        if eliminados:
            logger.info(
                f"[REGISTRY] Cleanup: {len(eliminados)} "
                f"engines eliminados")
        return len(eliminados)

    def list_active(self) -> list:
        """Lista org_ids con engines activos en memoria."""
        with self._session_lock:
            return [
                {
                    "org_id": org_id,
                    "mes_actual": s.engine.mes_actual,
                    "last_used": s.last_used.isoformat(),
                    "simulacion_id": s.simulacion_id,
                }
                for org_id, s in self._sessions.items()
            ]

    # ── Métodos privados ─────────────────────────────

    def _crear_nuevo(
        self,
        org_id: str,
        seed: int
    ) -> Any:
        """Crea engine nuevo y registra simulacion en DB."""
        import uuid
        SimulationEngine = _get_engine_class()
        engine = SimulationEngine()
        engine.inicializar(org_id=org_id, seed=seed)

        sim_id = str(uuid.uuid4())
        try:
            with connect(_get_db_path()) as conn:
                cur = conn.cursor()

                cur.execute("""
                    SELECT id FROM calibracion
                    WHERE organizacion_id = ?
                    ORDER BY created_at DESC LIMIT 1
                """, (org_id,))
                cal_row = cur.fetchone()
                cal_id = cal_row[0] if cal_row else None

                cur.execute("""
                    INSERT INTO simulacion
                    (id, calibracion_id, organizacion_id,
                     seed, meses_simulados, fecha_ejecucion,
                     baseline_iep_max, baseline_meses,
                     estado_final, created_at)
                    VALUES (?,?,?,?,0,?,?,0,?,?)
                """, (
                    sim_id, cal_id, org_id, seed,
                    datetime.now().isoformat(),
                    float(getattr(engine,
                        'iep_max_baseline', 0.0)),
                    "EN_CURSO",
                    datetime.now().isoformat()
                ))
                conn.commit()

        except Exception as e:
            logger.error(
                f"[REGISTRY] Error creando simulacion: {e}")
            # sim_id sigue siendo válido para la sesión
            # aunque no quedó en DB

        session = EngineSession(
            engine=engine,
            org_id=org_id,
            simulacion_id=sim_id,
            seed=seed
        )
        self._sessions[org_id] = session
        logger.info(
            f"[REGISTRY] Engine nuevo: {org_id[:8]} "
            f"sim={sim_id[:8]}")
        return engine

    def _reconstruir_desde_db(
        self,
        org_id: str,
        seed: int
    ) -> Optional[Any]:
        """
        Reconstruye engine desde estado persistido en DB.

        Prioridad de reconstrucción (Flujo C):
        1. Sesión dashboard activa (EN_CURSO en simulacion
           + snapshots en agente_estado_simulacion)
           → continúa desde el último tick del dashboard

        2. Batch completado (COMPLETADO en simulacion
           + estado en simulacion_agente_estado_final)
           → continúa desde el mes final del batch

        3. Sin estado previo → None (crear nuevo)

        [EVIDENCIA DIRECTA] 2026-07-09 — Flujo C
        Protocolo ODD 2020.
        """
        try:
            with connect(_get_db_path()) as conn:
                cur = conn.cursor()

                # ── PRIORIDAD 1: sesión dashboard activa ──
                cur.execute("""
                    SELECT id, seed, meses_simulados
                    FROM simulacion
                    WHERE organizacion_id = ?
                      AND estado_final = 'EN_CURSO'
                    ORDER BY created_at DESC
                    LIMIT 1
                """, (org_id,))
                sim_row = cur.fetchone()

                if sim_row:
                    sim_id, sim_seed, meses = sim_row
                    cur.execute("""
                        SELECT COUNT(*)
                        FROM agente_estado_simulacion
                        WHERE simulacion_id = ?
                    """, (sim_id,))
                    n_snap = cur.fetchone()[0]

                    if n_snap > 0:
                        engine = self._reconstruir_desde_snapshots(
                            cur, org_id, sim_id,
                            sim_seed or seed, meses)
                        if engine:
                            return engine

                # ── PRIORIDAD 2: batch completado ──────────
                cur.execute("""
                    SELECT id, seed, meses_simulados
                    FROM simulacion
                    WHERE organizacion_id = ?
                      AND estado_final = 'COMPLETADO'
                    ORDER BY created_at DESC
                    LIMIT 1
                """, (org_id,))
                batch_row = cur.fetchone()

                if batch_row:
                    sim_id, sim_seed, meses = batch_row
                    cur.execute("""
                        SELECT COUNT(*)
                        FROM simulacion_agente_estado_final
                        WHERE simulacion_id = ?
                    """, (sim_id,))
                    n_final = cur.fetchone()[0]

                    if n_final > 0:
                        engine = self._reconstruir_desde_estado_final(
                            cur, org_id, sim_id,
                            sim_seed or seed, meses, sim_id)
                        if engine:
                            # Marcar nueva sesión EN_CURSO
                            import uuid
                            nueva_sim_id = str(uuid.uuid4())

                            # Obtener calibracion_id para esta org
                            cur.execute("""
                                SELECT id FROM calibracion
                                WHERE organizacion_id = ?
                                ORDER BY created_at DESC LIMIT 1
                            """, (org_id,))
                            cal_row = cur.fetchone()
                            cal_id = cal_row[0] if cal_row else None

                            cur.execute("""
                                INSERT INTO simulacion
                                (id, calibracion_id,
                                 organizacion_id, seed,
                                 meses_simulados, fecha_ejecucion,
                                 baseline_iep_max, baseline_meses,
                                 estado_final, created_at)
                                VALUES (?,?,?,?,?,?,0,0,'EN_CURSO',?)
                            """, (
                                nueva_sim_id, cal_id, org_id,
                                sim_seed or seed, meses,
                                datetime.now().isoformat(),
                                datetime.now().isoformat()
                            ))
                            conn.commit()

                            session = EngineSession(
                                engine=engine,
                                org_id=org_id,
                                simulacion_id=nueva_sim_id,
                                seed=sim_seed or seed
                            )
                            self._sessions[org_id] = session
                            logger.info(
                                f"[REGISTRY] Reconstruido desde "
                                f"batch: {org_id[:8]} "
                                f"mes={meses}")
                            return engine

                return None

        except Exception as e:
            logger.error(
                f"[REGISTRY] Error reconstruyendo: {e}")
            return None

    def _reconstruir_desde_snapshots(
        self,
        cur,
        org_id: str,
        sim_id: str,
        seed: int,
        meses: int
    ) -> Optional[Any]:
        """Reconstruye desde agente_estado_simulacion (dashboard)."""
        try:
            SimulationEngine = _get_engine_class()
            engine = SimulationEngine()
            engine.inicializar(org_id=org_id, seed=seed)
            engine.mes_actual = meses

            cur.execute("""
                SELECT agente_id, irc, ira, iep,
                       estado_r5, tendencia,
                       hist_igr_json, hist_iep_json,
                       dims_mp_json
                FROM agente_estado_simulacion
                WHERE simulacion_id = ?
                  AND mes = (
                      SELECT MAX(mes)
                      FROM agente_estado_simulacion
                      WHERE simulacion_id = ?
                  )
            """, (sim_id, sim_id))
            snapshots = {r[0]: r for r in cur.fetchall()}

            for agente in engine.agentes:
                snap = snapshots.get(agente.id)
                if snap:
                    agente.irc       = float(snap[1] or 0)
                    agente.ira       = float(snap[2] or 0)
                    agente.iep       = float(snap[3] or 0)
                    agente.estado_r5 = snap[4] or 'R1_NORMAL'
                    agente.tendencia = snap[5] or 'ESTABLE'
                    if snap[6]:
                        agente.hist_igr = json.loads(snap[6])
                    if snap[7]:
                        agente.hist_iep = json.loads(snap[7])
                    if snap[8]:
                        agente.dims_micropulso = json.loads(
                            snap[8])

            session = EngineSession(
                engine=engine,
                org_id=org_id,
                simulacion_id=sim_id,
                seed=seed
            )
            self._sessions[org_id] = session
            logger.info(
                f"[REGISTRY] Reconstruido desde dashboard: "
                f"{org_id[:8]} mes={meses} "
                f"snap={len(snapshots)}")
            return engine
        except Exception as e:
            logger.error(
                f"[REGISTRY] Error reconstruyendo snapshots: {e}")
            return None

    def _reconstruir_desde_estado_final(
        self,
        cur,
        org_id: str,
        sim_id: str,
        seed: int,
        meses: int,
        batch_sim_id: str
    ) -> Optional[Any]:
        """Reconstruye desde simulacion_agente_estado_final (batch)."""
        try:
            SimulationEngine = _get_engine_class()
            engine = SimulationEngine()
            engine.inicializar(org_id=org_id, seed=seed)
            engine.mes_actual = meses

            cur.execute("""
                SELECT agente_id, irc, ira, iep,
                       estado_r5, tendencia,
                       hist_igr_json, hist_iep_json,
                       dims_mp_json
                FROM simulacion_agente_estado_final
                WHERE simulacion_id = ?
            """, (batch_sim_id,))
            estados = {r[0]: r for r in cur.fetchall()}

            for agente in engine.agentes:
                snap = estados.get(agente.id)
                if snap:
                    agente.irc       = float(snap[1] or 0)
                    agente.ira       = float(snap[2] or 0)
                    agente.iep       = float(snap[3] or 0)
                    agente.estado_r5 = snap[4] or 'R1_NORMAL'
                    agente.tendencia = snap[5] or 'ESTABLE'
                    if snap[6]:
                        agente.hist_igr = json.loads(snap[6])
                    if snap[7]:
                        agente.hist_iep = json.loads(snap[7])
                    if snap[8]:
                        agente.dims_micropulso = json.loads(
                            snap[8])

            logger.info(
                f"[REGISTRY] Estado restaurado desde batch: "
                f"{len(estados)} agentes")
            return engine
        except Exception as e:
            logger.error(
                f"[REGISTRY] Error reconstruyendo batch: {e}")
            return None


# ── Instancia singleton global ────────────────────────
engine_registry = EngineRegistry()


def get_engine(org_id: str) -> Optional[Any]:
    """Shortcut: obtiene engine activo o None."""
    return engine_registry.get(org_id)


def get_or_create_engine(
    org_id: str,
    seed: int = 42
) -> Any:
    """Shortcut: obtiene o crea engine para la org."""
    return engine_registry.get_or_create(org_id, seed)
