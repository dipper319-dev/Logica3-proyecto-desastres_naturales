# src/analytics.py
from collections import defaultdict
from typing import Dict, List, Tuple, Any, Union

def total_resources_by_disaster_type(data: List[Dict[str, Any]]) -> Dict[str, Dict[str, int]]:
    """
    Calcula el total de recursos desplegados por tipo de desastre.
    Devuelve un dict: { disasterType: {"personnel": total, "equipment": total, "count": n_events} }
    """
    totals: Dict[str, Dict[str, int]] = defaultdict(lambda: {"personnel": 0, "equipment": 0, "count": 0})
    for ev in data:
        dtype = ev.get("disasterType", "unknown")
        res = ev.get("resourcesDeployed", {}) or {}
        totals[dtype]["personnel"] += int(res.get("personnel", 0))
        totals[dtype]["equipment"] += int(res.get("equipment", 0))
        totals[dtype]["count"] += 1
    return dict(totals)

def average_resources_per_event_by_type(data: List[Dict[str, Any]]) -> Dict[str, Dict[str, float]]:
    """
    Calcula el promedio de recursos desplegados por evento, agrupado por tipo de desastre,
    recibiendo el dataset completo.
    Devuelve: { disasterType: {"personnel": avg_personnel, "equipment": avg_equipment} }
    """
    totals = total_resources_by_disaster_type(data)
    averages: Dict[str, Dict[str, float]] = {}
    for dtype, vals in totals.items():
        count = vals.get("count", 1) or 1
        averages[dtype] = {
            "personnel": vals["personnel"] / count,
            "equipment": vals["equipment"] / count
        }
    return averages

def average_resources_per_event(totals_or_data: Union[Dict[str, Dict[str, int]], List[Dict[str, Any]]]) -> Dict[str, Dict[str, float]]:
    """
    Wrapper flexible: acepta O PUEDE aceptar:
      - el dict 'totals' producido por total_resources_by_disaster_type
      - o la lista completa de eventos (data).
    Devuelve promedios por tipo en la forma:
      { dtype: {"personnel": avg_personnel, "equipment": avg_equipment} }
    """
    # Si le pasaron la lista original de eventos
    if isinstance(totals_or_data, list):
        return average_resources_per_event_by_type(totals_or_data)

    # Si le pasaron el dict de totales
    if isinstance(totals_or_data, dict):
        averages: Dict[str, Dict[str, float]] = {}
        for dtype, vals in totals_or_data.items():
            count = vals.get("count", 1) or 1
            personnel = vals.get("personnel", 0)
            equipment = vals.get("equipment", 0)
            averages[dtype] = {
                "personnel": personnel / count,
                "equipment": equipment / count
            }
        return averages

    return {}

def most_affected_city(by_location: Dict[str, List[Dict[str, Any]]]) -> Tuple[Union[str, None], List[Dict[str, Any]]]:
    """
    Devuelve la ciudad con más eventos y la lista de eventos en esa ciudad.
    Si by_location está vacío devuelve (None, []).
    """
    if not by_location:
        return None, []
    city, events = max(by_location.items(), key=lambda kv: len(kv[1]))
    return city, events

if __name__ == "__main__":
    sample = [
        {"disasterType": "earthquake", "resourcesDeployed": {"personnel": 100, "equipment": 20}, "location": "CityA"},
        {"disasterType": "flood", "resourcesDeployed": {"personnel": 200, "equipment": 50}, "location": "CityB"},
        {"disasterType": "earthquake", "resourcesDeployed": {"personnel": 150, "equipment": 30}, "location": "CityA"},
    ]
    totals = total_resources_by_disaster_type(sample)
    averages_from_totals = average_resources_per_event(totals)
    averages_from_data = average_resources_per_event(sample)
    by_loc = {}
    for ev in sample:
        by_loc.setdefault(ev["location"], []).append(ev)
    city, events = most_affected_city(by_loc)

    print("Totals:", totals)
    print("Averages (from totals):", averages_from_totals)
    print("Averages (from data):", averages_from_data)
    print("Most affected city:", city, "events:", len(events))
