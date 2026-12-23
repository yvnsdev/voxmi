# social.py
# Red organizacional small-world VoxMi MVP

import random


def construir_red_small_world(
    agentes_por_centro,
    k=6,
    p=0.15,
    puentes_intercentro=0.02
):
    """
    Construye red small-world organizacional.
    """

    conexiones = {}

    # =====================================================
    # REDES INTERNAS POR CENTRO
    # =====================================================

    for centro, agentes in agentes_por_centro.items():

        n = len(agentes)

        # Centros muy pequeños
        if n < 3:

            for i, a1 in enumerate(agentes):

                for a2 in agentes[i + 1:]:

                    peso = random.uniform(0.2, 0.5)

                    conexiones[(a1.id, a2.id)] = {
                        "peso": peso,
                        "tipo": "completa"
                    }

                    conexiones[(a2.id, a1.id)] = {
                        "peso": peso,
                        "tipo": "completa"
                    }

            continue

        # =================================================
        # RED REGULAR LOCAL
        # =================================================

        for i, a1 in enumerate(agentes):

            for j in range(1, k // 2 + 1):

                a2 = agentes[(i + j) % n]

                peso = random.uniform(0.2, 0.5)

                conexiones[(a1.id, a2.id)] = {
                    "peso": peso,
                    "tipo": "local"
                }

                conexiones[(a2.id, a1.id)] = {
                    "peso": peso,
                    "tipo": "local"
                }

        # =================================================
        # RECONEXIONES SMALL-WORLD
        # =================================================

        for i, a1 in enumerate(agentes):

            for j in range(1, k // 2 + 1):

                if random.random() < p:

                    a2_original = agentes[(i + j) % n]

                    conexiones.pop((a1.id, a2_original.id), None)
                    conexiones.pop((a2_original.id, a1.id), None)

                    # Vecinos existentes
                    vecinos_actuales = {
                        destino
                        for (origen, destino) in conexiones.keys()
                        if origen == a1.id
                    }

                    candidatos = [
                        a for a in agentes
                        if a.id != a1.id
                        and a.id not in vecinos_actuales
                    ]

                    if candidatos:

                        a2_nuevo = random.choice(candidatos)

                        peso = random.uniform(0.2, 0.5)

                        conexiones[(a1.id, a2_nuevo.id)] = {
                            "peso": peso,
                            "tipo": "aleatorio"
                        }

                        conexiones[(a2_nuevo.id, a1.id)] = {
                            "peso": peso,
                            "tipo": "aleatorio"
                        }

    # =====================================================
    # PUENTES INTER-CENTRO
    # =====================================================

    centros = list(agentes_por_centro.keys())

    for i, centro_a in enumerate(centros):

        for centro_b in centros[i + 1:]:

            if random.random() < puentes_intercentro:

                agente_a = random.choice(
                    agentes_por_centro[centro_a]
                )

                agente_b = random.choice(
                    agentes_por_centro[centro_b]
                )

                peso = random.uniform(0.1, 0.3)

                conexiones[(agente_a.id, agente_b.id)] = {
                    "peso": peso,
                    "tipo": "intercentro"
                }

                conexiones[(agente_b.id, agente_a.id)] = {
                    "peso": peso,
                    "tipo": "intercentro"
                }

    return conexiones


def construir_indice_vecinos(conexiones):
    """
    Índice rápido de vecinos.
    """

    indice = {}

    for (origen, destino), data in conexiones.items():

        if origen not in indice:
            indice[origen] = []

        indice[origen].append(
            (destino, data["peso"])
        )

    return indice


def obtener_vecinos(agente_id, indice_vecinos):
    """
    Obtiene vecinos desde índice rápido.
    """

    return indice_vecinos.get(agente_id, [])