# main.py
import argparse
import random
from pprint import pprint

from src.generator import generate_dataset, save_to_json
from src.hash_table import group_by_disaster_type, group_by_location, load_disaster_data
from src.analytics import total_resources_by_disaster_type, average_resources_per_event, most_affected_city
from src.bloom_filter import BloomFilter
from src.reservoir_sampling import reservoir_sampling
from src.hyperloglog import HyperLogLog
from src.frequency_moments import frequency_moment_0, frequency_moment_1
from src.dgim import DGIM
from src.mapreduce import run_mapreduce
from src.visualization import plot_disasters_by_type, plot_resources_by_type, plot_top_cities

# Markov
from src.markov import build_transition_matrix, stationary_distribution, expected_hitting_time, simulate_chain

# W4 extras (join + costs + benchmark)
from src.mapreduce_join import generate_resources_for_incidents, build_incident_reports
from src.costs import estimate_incident_cost, estimate_station_costs

# benchmark helper (file created earlier)
import os

# -----------------------------
# Helpers
# -----------------------------
import math


def smooth_boost(avg, scale):
    """
    Función suave para convertir un promedio (avg) en un valor [0,1) monotónico.
    Forma: 1 - exp(-avg/scale)
    """
    return 1.0 - math.exp(-avg / float(scale))


# -----------------------------
# WORKSHOP 1
# -----------------------------
def run_workshop1():
    print("\n=== WORKSHOP 1 ===")
    # 1. Generar y guardar datos
    data = generate_dataset()  # default n=300
    save_to_json(data)

    # 2. Cargar y agrupar
    data = load_disaster_data()
    by_type = group_by_disaster_type(data)
    by_location = group_by_location(data)

    # 3. Análisis
    totals = total_resources_by_disaster_type(data)
    averages = average_resources_per_event(totals)
    city, events = most_affected_city(by_location)

    # 4. Resultados
    print("\n Promedios por tipo de desastre:")
    for dtype, avg in averages.items():
        print(f"  - {dtype}: {avg}")

    print(f"\n Ciudad más afectada: {city} con {len(events)} eventos")
    return data, by_type, by_location, totals


# -----------------------------
# WORKSHOP 2
# -----------------------------
def run_workshop2(data):
    print("\n=== WORKSHOP 2 ===")

    # Bloom Filter
    bf = BloomFilter(size=1000, hash_count=4)
    for event in data:
        bf.add(event["disasterType"])
    print("\n Bloom Filter:")
    print("¿Se asignó 'earthquake'? ->", bf.check("earthquake"))
    print("¿Se asignó 'hurricane'? ->", bf.check("hurricane"))

    # Reservoir Sampling
    sample = reservoir_sampling(data, k=10)
    print("\n Reservoir Sampling (10 eventos):")
    for ev in sample:
        print(f"- {ev['disasterType']} en {ev['location']}")

    # HyperLogLog
    hll = HyperLogLog(b=10)
    for ev in data:
        hll.add(ev["location"])
    print("\n Estimación de ciudades únicas:", hll.count())

    hll_types = HyperLogLog(b=10)
    for ev in data:
        hll_types.add(ev["disasterType"])
    print(" Estimación de tipos de desastre únicos:", hll_types.count())

    # Frequency Moments
    m0 = frequency_moment_0(data)
    m1 = frequency_moment_1(data)
    print("\n Frequency Moments:")
    print("Momento 0 (total eventos):", m0)
    print("Momento 1 (suma de recursos):", m1)

    # DGIM
    dgim = DGIM(window_size=100)
    for _ in range(50):  # simulamos flujo de 50 eventos urgentes/no urgentes
        bit = random.choice([0, 1])
        dgim.add_event(bit)
    print("\n DGIM (estimación de urgencias recientes):", dgim.count_recent())


# -----------------------------
# WORKSHOP 3 (MapReduce + Markov)
# -----------------------------
def run_workshop3(data, totals):
    print("\n=== WORKSHOP 3 ===")

    # MapReduce: agregación de recursos por tipo en paralelo
    result = run_mapreduce(data, workers=4)
    print(" Recursos totales por tipo de desastre (procesados en paralelo):")
    for dtype, resources in result.items():
        print(f"- {dtype}: {resources}")

    # -------------------------
    # ANCLAJE: Integración Markov (W3)
    # -------------------------
    print("\n Análisis Markoviano por tipo de desastre (W3):")
    # estados definidos para todas las cadenas
    STATES = ['alert', 'deployment', 'active_response', 'recovery', 'standby']
    markov_summaries = {}

    for dtype, res in result.items():
        personnel = res.get("personnel", 0)
        equipment = res.get("equipment", 0)

        # Heurística mejorada y suave: boost depende de recursos PROMEDIO por evento del tipo
        type_totals = totals.get(dtype, {})
        count = type_totals.get("count", 1) or 1
        avg_personnel = personnel / count
        avg_equipment = equipment / count

        # usamos smooth_boost con escalas más grandes para evitar saturación
        bp = 0.6 * smooth_boost(avg_personnel, scale=1200.0)
        be = 0.4 * smooth_boost(avg_equipment, scale=300.0)
        recovery_boost = float(bp + be)
        # no cap fuerte: pero limitar a <1
        recovery_boost = min(recovery_boost, 0.99)

        # construir P con la influencia de recursos
        P = build_transition_matrix(STATES, resource_influence={'recovery_boost': recovery_boost})

        # distribución estacionaria
        pi = stationary_distribution(P)

        # tiempo esperado hasta resolución (recovery o standby) desde 'alert' (index 0)
        start_idx = STATES.index('alert')
        target_idx = [STATES.index('recovery'), STATES.index('standby')]
        t_hit = expected_hitting_time(P, start_idx, target_idx)

        # Conversión opcional pasos -> horas (ajusta factor)
        paso_a_horas = 2.0  # 1 paso = 2 horas (ajusta según tu modelado)
        t_hit_horas = t_hit * paso_a_horas

        # simulación corta para ver trayectorias empíricas
        traj = simulate_chain(P, start_state=start_idx, steps=15)

        # guardar resumen
        markov_summaries[dtype] = {
            "P": P,
            "stationary": dict(zip(STATES, pi)),
            "expected_steps": t_hit,
            "expected_hours": t_hit_horas,
            "trajectory": [STATES[i] for i in traj],
            "personnel": personnel,
            "equipment": equipment,
            "count": count,
            "avg_personnel": avg_personnel,
            "avg_equipment": avg_equipment,
            "recovery_boost": recovery_boost,
        }

        print(f"\nTipo: {dtype}")
        print(f"  - Recursos totales (personnel={personnel}, equipment={equipment}, eventos={count})")
        print(f"  - Avg por evento (personnel={avg_personnel:.2f}, equipment={avg_equipment:.2f})")
        print(f"  - Recovery boost (heurístico): {recovery_boost:.4f}")
        print("  - Distribución estacionaria (pi):")
        for s, p in zip(STATES, pi):
            print(f"     {s:15}: {p:.4f}")
        print(f"  - Tiempo esperado hasta resolución (desde 'alert'): {t_hit:.3f} pasos ({t_hit_horas:.2f} horas)")
        print("  - Trayectoria simulada (estados):", [STATES[i] for i in traj])

    return markov_summaries


# -----------------------------
# WORKSHOP 4 (MapReduce JOIN + Costs + Visualization)
# -----------------------------
def run_workshop4(data, by_type, by_location, totals, markov_summaries, run_join_and_costs=True):
    print("\n=== WORKSHOP 4 ===")

    # Visualizaciones
    plot_disasters_by_type(by_type)
    plot_resources_by_type(totals)
    plot_top_cities(by_location, top_n=5)

    # MapReduce JOIN + Costs (opcional)
    if run_join_and_costs:
        print("\n Ejecutando MapReduce JOIN y cálculo de costos (W4 extras)...")
        # generamos recursos sintéticos ligados a incidents
        resources = generate_resources_for_incidents(data, p_attach=0.8, max_resources_per_incident=4, seed=42)
        reports = build_incident_reports(data, resources)

        print("\n Ejemplos de reportes por incidente (5 primeros):")
        for r in reports[:5]:
            cost_est = estimate_incident_cost(r)
            print(f"- incident {r['incident_id']}: num_res={r['num_resources']}, total_amount={r['total_resource_amount']}, cost_est={cost_est:.2f}")

        # Costos de estaciones (ejemplo)
        station_cost = estimate_station_costs(num_stations=10, cost_per_station=250000.0)
        print("\n Estimación costos estaciones:", station_cost)

    # Mostrar resumen Markov (opcional visual)
    # plot_markov_stationary would be a function in visualization to plot markov_summaries if implemented
    # if you added such function you can call it here:
    # from src.visualization import plot_markov_stationary
    # plot_markov_stationary(markov_summaries)

    print("\n WORKSHOP 4 finalizado.")


# -----------------------------
# MAIN
# -----------------------------
def main(args):
    # run workshops
    data, by_type, by_location, totals = run_workshop1()
    run_workshop2(data)
    markov_summaries = run_workshop3(data, totals)
    run_workshop4(data, by_type, by_location, totals, markov_summaries, run_join_and_costs=not args.no_join)

    # optional: run benchmark script if requested
    if args.benchmark:
        # run the external script
        print("\n Ejecutando benchmark_mapreduce.py (esto puede tardar)...")
        os.system("python benchmark_mapreduce.py")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--benchmark", action="store_true", help="Ejecutar benchmark_mapreduce.py al final (genera bench_results.csv)")
    parser.add_argument("--no-join", action="store_true", help="No ejecutar join/cálculo de costos en W4")
    args = parser.parse_args()
    main(args)
