# backend/app/core/abm/swarm/abm_snapshot_formatter.py

def formatear_snapshot(estado):
    """
    Formatea el estado del engine para enviarlo al frontend.
    """
    if not estado:
        return {
            "organizacion_id": None,
            "mes_actual": 0,
            "total_agentes": 0,
            "agentes": []
        }
    
    if isinstance(estado, dict):
        agentes_raw = estado.get("agentes", [])
        
        agentes_formateados = []
        for a in agentes_raw:
            if hasattr(a, 'to_dict'):
                agente_dict = a.to_dict()
            elif isinstance(a, dict):
                agente_dict = a.copy()
            else:
                agente_dict = {
                    "id": getattr(a, 'id', 'unknown'),
                    "estado": getattr(a, 'estado', 'R0_ESTABLE'),
                    "iep": getattr(a, 'iep', 2.5),
                    "igr": getattr(a, 'igr', 0.3),
                }
            
            # [CORRECCIÓN] Mapear centro_costo_id → centro_id
            if 'centro_costo_id' in agente_dict and agente_dict['centro_costo_id']:
                agente_dict['centro_id'] = agente_dict['centro_costo_id']
            elif 'centro_id' not in agente_dict or not agente_dict['centro_id']:
                # Intentar obtener de otras fuentes
                centro_id = (
                    getattr(a, 'centro_id', None) or 
                    getattr(a, 'centro_costo_id', None) or
                    agente_dict.get('centro_costo_id')
                )
                agente_dict['centro_id'] = centro_id or 'unknown'
            
            # [CORRECCIÓN] Asegurar que x e y existan (iniciales en 0)
            if 'x' not in agente_dict:
                agente_dict['x'] = 0.0
            if 'y' not in agente_dict:
                agente_dict['y'] = 0.0
            
            # [CORRECCIÓN] Mantener compatibilidad con campos existentes
            if 'rc' in agente_dict:
                agente_dict['irc'] = agente_dict['rc']  # Alias para frontend
            
            agentes_formateados.append(agente_dict)
        
        return {
            "organizacion_id": estado.get("organizacion_id"),
            "mes_actual": estado.get("mes_actual", 0),
            "total_agentes": len(agentes_formateados),
            "agentes": agentes_formateados,
            # Campos adicionales que el frontend puede esperar
            "iep_global": estado.get("iep_global", 0),
            "igr_global": estado.get("igr_global", 0),
            "distribucion_estados": estado.get("distribucion_estados", {})
        }
    
    return {
        "organizacion_id": None,
        "mes_actual": 0,
        "total_agentes": 0,
        "agentes": []
    }