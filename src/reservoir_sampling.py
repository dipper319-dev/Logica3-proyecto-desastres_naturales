# src/reservoir_sampling.py
import random
from typing import List, Any

def reservoir_sampling(data: List[Any], k: int = 10) -> List[Any]:
    reservoir = []
    for i, item in enumerate(data):
        if i < k:
            reservoir.append(item)
        else:
            j = random.randint(0, i)
            if j < k:
                reservoir[j] = item
    return reservoir

if __name__ == "__main__":
    data = list(range(100))
    sample = reservoir_sampling(data, k=10)
    print("Muestra seleccionada:", sample)
