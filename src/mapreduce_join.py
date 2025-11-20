# src/mapreduce_join.py
"""
MapReduce-style join entre incidentes y recursos asociados.
Se asume que los incidentes tienen un campo '_id' único (como lo genera generator.py)
y que la lista 'resources' contiene entradas con campo 'incident_id' apuntando a ese _id.

Funciones principales:
- join_incidents_with_resources(incidents, resources, incident_key='_id', resource_key='incident_id')
- generate_resources_for_incidents(incidents, p_attach=0.8)  -> ayuda a crear un dataset 'resources' si aún no existe
- build_incident_reports(incidents, resources, incident_key, resource_key) -> wrapper que devuelve reportes listos
"""

from typing import List, Dict, Any
from collections import defaultdict
import random

def join_incidents_with_resources(
    incidents: List[Dict[str, Any]],
    resources: List[Dict[str, Any]],
    incident_key: str = "_id",
    resource_key: str = "incident_id"
) -> List[Dict[str, Any]]:
    """
    Realiza un join simple (uno a muchos) entre incidents y resources usando los campos indicados.
    Devuelve una lista de report dicts: { "incident": <incident>, "resources": [<res1>, <res2>, ...] }
    """
    by_id = defaultdict(list)
    for r in resources:
        key = r.get(resource_key)
        if key is not None:
            by_id[key].append(r)

    reports = []
    for inc in incidents:
        iid = inc.get(incident_key)
        reports.append({
            "incident": inc,
            "resources": by_id.get(iid, [])
        })
    return reports

def generate_resources_for_incidents(
    incidents: List[Dict[str, Any]],
    p_attach: float = 0.8,
    max_resources_per_incident: int = 5,
    seed: int = None
) -> List[Dict[str, Any]]:
    """
    Crea un conjunto sintético de 'resources' ligados a incidentes (útil si no tienes fuente separada).
    - p_attach: probabilidad de que un incidente reciba al menos un recurso.
    - max_resources_per_incident: máximo recursos que se asignarán a un incidente.
    Devuelve lista de recursos con campo 'incident_id' apuntando a incident['_id'].
    """
    if seed is not None:
        random.seed(seed)

    resources = []
    for inc in incidents:
        if random.random() <= p_attach:
            n = random.randint(1, max_resources_per_incident)
            for j in range(n):
                res = {
                    "resource_id": f"res_{inc.get('_id')}_{j}",
                    "incident_id": inc.get("_id"),
                    "resourceType": random.choice(["medical", "food", "shelter", "transportation", "communication"]),
                    "amount": random.randint(1, 500),
                    "urgency": random.choice(["low", "medium", "high"])
                }
                resources.append(res)
    return resources

def build_incident_reports(
    incidents: List[Dict[str, Any]],
    resources: List[Dict[str, Any]],
    incident_key: str = "_id",
    resource_key: str = "incident_id"
) -> List[Dict[str, Any]]:
    """
    Wrapper: genera reports a partir de incidents y resources.
    Además incluye un resumen rápido por incidente (total resources amount, count, urgencies).
    """
    joined = join_incidents_with_resources(incidents, resources, incident_key, resource_key)
    reports = []
    for entry in joined:
        inc = entry["incident"]
        res_list = entry["resources"]
        total_amount = sum(r.get("amount", 0) for r in res_list)
        counts_by_type = {}
        urgency_counts = {"low": 0, "medium": 0, "high": 0}
        for r in res_list:
            rt = r.get("resourceType", "unknown")
            counts_by_type[rt] = counts_by_type.get(rt, 0) + 1
            u = r.get("urgency")
            if u in urgency_counts:
                urgency_counts[u] += 1
        reports.append({
            "incident_id": inc.get(incident_key),
            "disasterType": inc.get("disasterType"),
            "location": inc.get("location"),
            "dateOccurred": inc.get("dateOccurred"),
            "num_resources": len(res_list),
            "total_resource_amount": total_amount,
            "resources_by_type": counts_by_type,
            "urgency_counts": urgency_counts,
            "incident": inc,
            "resources": res_list
        })
    return reports

# Ejemplo rápido de uso en standalone
if __name__ == "__main__":
    # pequeño demo en modo standalone (no depende de otros módulos)
    import json
    from faker import Faker
    fake = Faker()
    # crear 5 incidentes de demo
    incidents = [{"_id": f"id_{i}", "disasterType": random.choice(["earthquake","flood","fire"]), "location": fake.city(), "dateOccurred": fake.iso8601()} for i in range(5)]
    resources = generate_resources_for_incidents(incidents, p_attach=1.0, max_resources_per_incident=3, seed=42)
    reports = build_incident_reports(incidents, resources)
    print("Incidents:", incidents)
    print("Resources:", resources)
    print("Reports (summary):")
    for r in reports:
        print(f"- incident {r['incident_id']}: num_resources={r['num_resources']}, total_amount={r['total_resource_amount']}")
