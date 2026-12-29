from app.services.api_monitor import (
    detect_latency_spike,
    save_monitoring_result,
    generate_incident_alert,
    calculate_api_reliability
)

# Test 1: Latency spike
print(
    "Latency Spike Test:",
    detect_latency_spike(2500, 887.97)
)

# Test 2: Simulate three consecutive failures
for i in range(3):
    save_monitoring_result(1, {
        "status": "offline",
        "performance": None,
        "latency_spike": False
    })

# Test 3: Check critical incident
print("Incident Alert:", generate_incident_alert(1))

# Test 4: Check reliability
print("API Reliability:", calculate_api_reliability(1), "%")