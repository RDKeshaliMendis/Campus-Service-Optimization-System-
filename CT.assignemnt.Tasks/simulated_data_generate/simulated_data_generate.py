import pandas as pd
import random
from datetime import datetime, timedelta
import os

# ----------------------------
# Parameters
# ----------------------------
num_requests = 300  #simulated requests
location_ids = [f"L{i:03}" for i in range(1, 11)]  
service_types = ["Cleaning", "Maintenance", "IT Support"]
priorities = ["High", "Medium", "Low"]
start_datetime = datetime(2025, 7, 10, 8, 30)  

# ----------------------------
# Generate random requests
# ----------------------------
simulated_requests = []

for i in range(1, num_requests + 1):
    request_id = f"R{i+10:03}"  #  this start from R011
    location_id = random.choice(location_ids)
    service_type = random.choice(service_types)
    priority = random.choice(priorities)
    
    # Random time increments between 0 and 4 hours
    minutes_to_add = random.randint(0, 8) * 30
    request_time = start_datetime + timedelta(minutes=minutes_to_add)
    
    simulated_requests.append({
        "RequestID": request_id,
        "LocationID": location_id,
        "ServiceType": service_type,
        "Priority": priority,
        "RequestTime": request_time.strftime("%d/%m/%Y %H:%M")
    })

# ----------------------------
# Save to Excel in specified folder
# ----------------------------
save_folder = r"C:\Users\HP\source\repos\CT.assignemnt.Task3\CT.assignemnt.Task3"
file_path = os.path.join(save_folder, "simulated_requests.xlsx")

df = pd.DataFrame(simulated_requests)
df.to_excel(file_path, index=False)

print(f"Generated {num_requests} simulated requests and saved to '{file_path}'")


