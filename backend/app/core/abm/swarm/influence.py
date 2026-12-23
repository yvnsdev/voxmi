# influence.py
# Propagación de influencia organizacional

DAMPING_FACTOR = 0.85


def calcular_influencia_recibida(agente, red, agentes_por_id):
    """
    Calcula influencia neta recibida desde vecinos.
    """

    influencia_negativa_total = 0.0
    influencia_protectora_total = 0.0
    num_vecinos = 0

    intensidad_por_estado = {
        'R4_NORMATIVO_CRITICO': 0.8,
        'R4_NORMATIVO': 0.6,
        'R3_SEDIMENTANDO': 0.4,
        'R2_INICIPIENTE': 0.2,
        'R1_NORMAL': 0.05,
        'R5_RECUPERACION': 0.1
    }

    for (origen, destino), data in red.items():

        if destino != agente.id:
            continue

        vecino = agentes_por_id.get(origen)

        if not vecino:
            continue

        num_vecinos += 1

        intensidad = intensidad_por_estado.get(
            vecino.estado,
            0.2
        )

        peso = data.get("peso", 1.0)

        # Influencia negativa
        influencia_negativa_total += (
            intensidad *
            (1 - vecino.resiliencia) *
            peso
        )

        # Influencia protectora
        if vecino.estado == 'R5_RECUPERACION':

            influencia_protectora_total += (
                0.3 *
                vecino.resiliencia *
                peso
            )

    # Normalización
    if num_vecinos > 0:

        influencia_negativa_total /= num_vecinos
        influencia_protectora_total /= num_vecinos

    # Influencia neta
    influencia_neta = (
        influencia_negativa_total -
        influencia_protectora_total
    )

    # Sensibilidad individual del receptor
    influencia_neta *= agente.susceptibilidad

    # Damping temporal
    influencia_neta *= DAMPING_FACTOR

    # Clipping
    influencia_neta = max(
        -0.5,
        min(0.5, influencia_neta)
    )

    return influencia_neta