import json
from collections import defaultdict

def load_disaster_data(filename="data/disasters.json"):
    with open(filename, "r") as f:
        return json.load(f)

def group_by_location(data):
    table = defaultdict(list)
    for event in data:
        table[event["location"]].append(event)
    return table

def group_by_disaster_type(data):
    table = defaultdict(list)
    for event in data:
        table[event["disasterType"]].append(event)
    return table

if __name__ == "__main__":
    data = load_disaster_data()
    by_location = group_by_location(data)
    by_type = group_by_disaster_type(data)

    print("Ciudades afectadas:", len(by_location))
    print("Tipos de desastre:", {k: len(v) for k, v in by_type.items()})
