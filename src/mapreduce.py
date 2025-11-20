# src/mapreduce.py
from multiprocessing import Pool
from typing import List, Dict, Any

def map_function(events_chunk: List[Dict[str, Any]]) -> Dict[str, Dict[str, int]]:
    partial_result: Dict[str, Dict[str, int]] = {}
    for event in events_chunk:
        dtype = event.get("disasterType", "unknown")
        res = event.get("resourcesDeployed", {})
        personnel = int(res.get("personnel", 0))
        equipment = int(res.get("equipment", 0))

        if dtype not in partial_result:
            partial_result[dtype] = {"personnel": 0, "equipment": 0}
        partial_result[dtype]["personnel"] += personnel
        partial_result[dtype]["equipment"] += equipment
    return partial_result

def reduce_function(results: List[Dict[str, Dict[str, int]]]) -> Dict[str, Dict[str, int]]:
    final_result: Dict[str, Dict[str, int]] = {}
    for partial in results:
        for dtype, resources in partial.items():
            if dtype not in final_result:
                final_result[dtype] = {"personnel": 0, "equipment": 0}
            final_result[dtype]["personnel"] += resources.get("personnel", 0)
            final_result[dtype]["equipment"] += resources.get("equipment", 0)
    return final_result

def run_mapreduce(data: List[Dict[str, Any]], workers: int = 4) -> Dict[str, Dict[str, int]]:
    if not data:
        return {}

    workers = max(1, min(workers, len(data)))
    chunk_size = (len(data) + workers - 1) // workers
    chunks = [data[i:i+chunk_size] for i in range(0, len(data), chunk_size)]

    if len(chunks) == 1 or workers == 1:
        mapped = [map_function(chunks[0])]
    else:
        with Pool(processes=workers) as pool:
            mapped = pool.map(map_function, chunks)

    reduced = reduce_function(mapped)
    return reduced

if __name__ == "__main__":
    sample_data = [
        {"disasterType": "earthquake", "resourcesDeployed": {"personnel": 100, "equipment": 20}},
        {"disasterType": "flood", "resourcesDeployed": {"personnel": 200, "equipment": 50}},
        {"disasterType": "earthquake", "resourcesDeployed": {"personnel": 150, "equipment": 30}},
    ]
    result = run_mapreduce(sample_data, workers=2)
    print("Resultado MapReduce:", result)
