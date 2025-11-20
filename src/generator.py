import json
import random
from faker import Faker
from datetime import datetime

fake = Faker()

def generate_disaster_event():
    return {
        "_id": fake.uuid4(),
        "disasterType": random.choice(["earthquake", "flood", "fire"]),
        "location": fake.city(),
        "resourcesDeployed": {
            "personnel": random.randint(50, 500),
            "equipment": random.randint(10, 100)
        },
        "dateOccurred": fake.date_time_this_year().isoformat()
    }

def generate_dataset(n=300):
    return [generate_disaster_event() for _ in range(n)]

def save_to_json(data, filename="data/disasters.json"):
    with open(filename, "w") as f:
        json.dump(data, f, indent=4)

if __name__ == "__main__":
    data = generate_dataset()
    save_to_json(data)
    print("Dataset generado con éxito en 'data/disasters.json'")
