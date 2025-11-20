# src/frequency_moments.py
def frequency_moment_0(data):
    return len(data)

def frequency_moment_1(data):
    total_personnel = sum(event.get("resourcesDeployed", {}).get("personnel", 0) for event in data)
    total_equipment = sum(event.get("resourcesDeployed", {}).get("equipment", 0) for event in data)
    return {"personnel": total_personnel, "equipment": total_equipment}

if __name__ == "__main__":
    sample_data = [
        {"resourcesDeployed": {"personnel": 100, "equipment": 20}},
        {"resourcesDeployed": {"personnel": 200, "equipment": 50}},
    ]
    print("Momento 0 (total despliegues):", frequency_moment_0(sample_data))
    print("Momento 1 (suma de recursos):", frequency_moment_1(sample_data))
