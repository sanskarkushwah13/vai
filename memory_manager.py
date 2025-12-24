import json
import os

MEMORY_FILE = "user_memory.json"

def initialize_memory():
    if not os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "w") as f:
            json.dump({"age": None, "income": None, "occupation": None}, f)

def update_memory(new_data):
    """Updates the memory file and returns any contradictions found."""
    with open(MEMORY_FILE, "r") as f:
        current_memory = json.load(f)
    
    contradictions = []
    for key, value in new_data.items():
        if value is not None:
            # Check for contradictions
            if current_memory[key] is not None and current_memory[key] != value:
                contradictions.append(f"{key}: changed from {current_memory[key]} to {value}")
            current_memory[key] = value
            
    with open(MEMORY_FILE, "w") as f:
        json.dump(current_memory, f, indent=4)
        
    return contradictions

def get_memory():
    with open(MEMORY_FILE, "r") as f:
        return json.load(f)