CREATE TABLE IF NOT EXISTS agente_estado_simulacion (
    id TEXT PRIMARY KEY DEFAULT (LOWER(HEX(RANDOMBLOB(16)))),
    simulacion_id TEXT NOT NULL,
    mes INTEGER NOT NULL,
    agente_id TEXT NOT NULL,
    centro_costo_id TEXT NOT NULL,
    pos_x REAL NOT NULL,
    pos_y REAL NOT NULL,
    estado_salud_mental TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (simulacion_id) REFERENCES simulacion (id),
    FOREIGN KEY (centro_costo_id) REFERENCES centro_costo (id)
);

CREATE INDEX IF NOT EXISTS idx_agente_estado_simulacion_sim_mes ON agente_estado_simulacion (simulacion_id, mes);
CREATE INDEX IF NOT EXISTS idx_agente_estado_simulacion_agente_id ON agente_estado_simulacion (agente_id);
