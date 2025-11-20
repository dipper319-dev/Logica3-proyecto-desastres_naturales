# src/costs.py
"""
Funciones de estimación de costos para el sistema de respuesta a desastres.
Incluye:
- estimate_station_costs
- compare_storage_vs_transport
- estimate_incident_cost (coste estimado por incidente según recursos usados)
"""

from typing import Dict

def estimate_station_costs(num_stations: int, cost_per_station: float, yearly_maintenance_rate: float = 0.1) -> Dict[str, float]:
    """
    Calcula costos de capital y mantenimiento anual para una cantidad de estaciones.
    """
    capital = float(num_stations) * float(cost_per_station)
    yearly = capital * float(yearly_maintenance_rate)
    return {"capital": capital, "yearly_maintenance": yearly}

def compare_storage_vs_transport(storage_cost_per_unit: float, transport_cost_per_unit: float, units: int, distance_factor: float = 1.0) -> Dict[str, float]:
    """
    Compara costo total de almacenar vs transportar una cantidad de unidades.
    distance_factor: multiplicador que modela distancia/tiempo (por ejemplo 1.2 = +20% transporte).
    """
    storage_total = float(storage_cost_per_unit) * int(units)
    transport_total = float(transport_cost_per_unit) * int(units) * float(distance_factor)
    return {"storage_total": storage_total, "transport_total": transport_total}

def estimate_incident_cost(resources_summary: dict, unit_costs: dict = None) -> float:
    """
    Estima costo de un incidente a partir de un resumen de recursos:
    resources_summary puede tener estructura como:
      {"resources_by_type": {"medical": 2, "food": 1}, "total_resource_amount": 500}
    unit_costs es un dict con costos por tipo (si no se pasa, usamos costes por defecto).
    """
    defaults = {
        "medical": 100.0,      # costo por unidad de recurso médico
        "food": 10.0,
        "shelter": 500.0,
        "transportation": 200.0,
        "communication": 50.0
    }
    unit_costs = unit_costs or defaults
    total = 0.0
    by_type = resources_summary.get("resources_by_type", {})
    # costear por cantidad de recursos (no por amount)
    for t, count in by_type.items():
        cost_per = unit_costs.get(t, 50.0)
        total += cost_per * count
    # añadir coste por la cantidad total como proxy (opcional)
    total_amount = resources_summary.get("total_resource_amount", 0)
    # asumimos un coste medio por 'unidad' de amount (p.ej 1 unit ~ 1 dólar)
    total += float(total_amount) * 1.0
    return total
