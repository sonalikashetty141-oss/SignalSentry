
from app.services.api_monitor import (
    check_api,
    count_consecutive_failures,
    generate_incident_alert,
    calculate_api_reliability,
    generate_incident_summary,
    calculate_standard_deviation,
    detect_anomaly,
     classify_anomaly_severity,
    get_historical_statistics
)

# ---------------------------------
# 1. Real API Monitoring
# ---------------------------------

result = check_api(
    "https://www.google.com",
    api_id=1
)

print("Monitoring Result:", result)


# ---------------------------------
# 2. Incident Intelligence
# ---------------------------------

failure_count = count_consecutive_failures(1)
print("Consecutive Failures:", failure_count)

alert = generate_incident_alert(1)
print("Incident Alert:", alert)


# ---------------------------------
# 3. API Reliability
# ---------------------------------

reliability = calculate_api_reliability(1)
print("API Reliability:", reliability, "%")


# ---------------------------------
# 4. Incident Summary
# ---------------------------------

summary = generate_incident_summary(1)
print("Incident Summary:", summary)


# ---------------------------------
# 5. Standard Deviation Test
# ---------------------------------

response_times = [800, 850, 900, 820, 880]

std_dev = calculate_standard_deviation(response_times)

print("Standard Deviation:", std_dev)


# ---------------------------------
# 6. Manual Anomaly Detection
# ---------------------------------

manual_test = detect_anomaly(
    response_time=3000,
    average_time=850,
    std_dev=50
)

print("Manual Anomaly Detection:", manual_test)


# ---------------------------------
# 7. Historical Statistics
# ---------------------------------

average, historical_std_dev = get_historical_statistics(1)

print("Historical Average:", average)
print("Historical Standard Deviation:", historical_std_dev)


# ---------------------------------
# 8. Anomaly Detection Testing
# ---------------------------------

normal_test = detect_anomaly(
    response_time=900,
    average_time=average,
    std_dev=historical_std_dev
)

high_test = detect_anomaly(
    response_time=1500,
    average_time=average,
    std_dev=historical_std_dev
)

extreme_test = detect_anomaly(
    response_time=3000,
    average_time=average,
    std_dev=historical_std_dev
)

print("Normal Response Test:", normal_test)
print("High Response Test:", high_test)
print("Extreme Response Test:", extreme_test)

# Test 4: Zero standard deviation

zero_std_test = detect_anomaly(
    response_time=3000,
    average_time=850,
    std_dev=0
)

print("Zero Standard Deviation Test:", zero_std_test)

# Test 5: Unusually low response time

low_test = detect_anomaly(
    response_time=400,
    average_time=850,
    std_dev=50
)

print("Low Response Test:", low_test)

# Test 6: Different historical response patterns

test_average = 1000
test_std_dev = 100

test_result = detect_anomaly(
    response_time=1400,
    average_time=test_average,
    std_dev=test_std_dev
)

print("Different Baseline Test:", test_result)

# Test 7: Boundary threshold test

boundary_test = detect_anomaly(
    response_time=1300,
    average_time=1000,
    std_dev=100
)

print("Boundary Test:", boundary_test)

# Test 8: Anomaly Severity Classification

warning_test = classify_anomaly_severity(
    response_time=1400,
    average_time=1000,
    std_dev=100
)

critical_test = classify_anomaly_severity(
    response_time=1600,
    average_time=1000,
    std_dev=100
)

normal_test = classify_anomaly_severity(
    response_time=1100,
    average_time=1000,
    std_dev=100
)

print("Warning Severity:", warning_test)
print("Critical Severity:", critical_test)
print("Normal Severity:", normal_test)

from app.api_monitor import generate_incident_alert

print("\nWARNING ALERT TEST:")

print(generate_incident_alert(1))