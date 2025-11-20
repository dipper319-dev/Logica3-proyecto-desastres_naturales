# src/visualization.py
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import seaborn as sns

sns.set(style="whitegrid")

def plot_disasters_by_type(by_type):
    types = list(by_type.keys())
    counts = [len(events) for events in by_type.values()]

    plt.figure(figsize=(8, 5))
    colors = cm.viridis([i / max(1, len(types)-1) for i in range(len(types))])
    plt.bar(types, counts, color=colors)
    plt.title("Eventos por tipo de desastre")
    plt.xlabel("Tipo de desastre")
    plt.ylabel("Número de eventos")
    plt.tight_layout()
    plt.show()

def plot_resources_by_type(totals):
    types = list(totals.keys())
    personnel = [totals[t]["personnel"] for t in types]
    equipment = [totals[t]["equipment"] for t in types]

    plt.figure(figsize=(8, 5))
    x = range(len(types))
    plt.bar(x, personnel, label="Personal", alpha=0.8)
    plt.bar(x, equipment, bottom=personnel, label="Equipos", alpha=0.8)
    plt.xticks(x, types)
    plt.title("Recursos desplegados por tipo de desastre")
    plt.xlabel("Tipo de desastre")
    plt.ylabel("Cantidad")
    plt.legend()
    plt.tight_layout()
    plt.show()

def plot_top_cities(by_location, top_n=5):
    city_counts = {city: len(events) for city, events in by_location.items()}
    sorted_cities = sorted(city_counts.items(), key=lambda x: x[1], reverse=True)[:top_n]

    cities = [c for c, _ in sorted_cities]
    counts = [cnt for _, cnt in sorted_cities]

    plt.figure(figsize=(8, 5))
    colors = cm.magma([i / max(1, len(cities)-1) for i in range(len(cities))])
    plt.bar(cities, counts, color=colors)
    plt.title(f"Top {top_n} ciudades más afectadas")
    plt.xlabel("Ciudad")
    plt.ylabel("Número de eventos")
    plt.tight_layout()
    plt.show()
