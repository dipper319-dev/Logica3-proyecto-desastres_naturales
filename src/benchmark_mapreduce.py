# benchmark_mapreduce.py
"""
Benchmark simple para medir tiempo de run_mapreduce variando workers.
Genera un dataset mayor (por defecto n=3000) para medir diferencias de tiempo.
Guarda resultados en 'bench_results.csv' y los imprime.
"""

import time
import csv
from src.mapreduce import run_mapreduce
from src.generator import generate_dataset

def benchmark(workers_list=None, n=3000, csv_out="bench_results.csv"):
    workers_list = workers_list or [1, 2, 4, 8]
    print(f"Generando dataset de tamaño {n}...")
    data = generate_dataset(n=n)
    results = []
    for w in workers_list:
        print(f"Corriendo MapReduce con workers={w} ...")
        t0 = time.time()
        _ = run_mapreduce(data, workers=w)
        dt = time.time() - t0
        print(f"  -> tiempo: {dt:.3f}s")
        results.append({"workers": w, "time_s": dt})
    # guardar CSV
    with open(csv_out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["workers", "time_s"])
        writer.writeheader()
        for r in results:
            writer.writerow(r)
    print(f"Benchmark guardado en {csv_out}")
    return results

if __name__ == "__main__":
    benchmark([1,2,4])
