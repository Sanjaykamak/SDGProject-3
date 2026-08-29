import json
import io
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:8002"


def get(path):
    with urllib.request.urlopen(BASE + path) as r:
        return json.load(r)


def post(path, payload=None, data=None, headers=None):
    body = data if data is not None else json.dumps(payload).encode()
    req = urllib.request.Request(BASE + path, data=body, method="POST")
    if headers:
        for k, v in headers.items():
            req.add_header(k, v)
    elif data is None:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def fail_post(path, payload=None, data=None, headers=None):
    try:
        post(path, payload=payload, data=data, headers=headers)
        return None
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


print("health", get("/api/health")["status"])
print("crops", len(get("/api/crops")))
print("map", len(get("/api/map")["farms"]))
print("crop-health", get("/api/crop-health")["count"])
print("alerts", get("/api/alerts")["count"])
print("recs", get("/api/recommendations")["count"])
print("history keys", list(get("/api/history").keys()))
print("data records", get("/api/data/stats")["records"])

d1 = post("/api/predict-disease", {
    "crop": "Tomato", "crop_age_days": 48, "temperature": 31, "humidity": 82,
    "rainfall": 6, "soil_moisture": 28, "soil_ph": 6.4, "soil_nitrogen": 48,
    "soil_phosphorus": 26, "soil_potassium": 38, "pest_pressure": 42,
})
d2 = post("/api/predict-disease", {
    "crop": "Tomato", "crop_age_days": 48, "temperature": 22, "humidity": 40,
    "rainfall": 0, "soil_moisture": 35, "soil_ph": 6.4, "soil_nitrogen": 48,
    "soil_phosphorus": 26, "soil_potassium": 38, "pest_pressure": 10,
})
print("disease humid", d1["risk_level"], round(d1["probability"], 3), "dry", d2["risk_level"], round(d2["probability"], 3))
assert d1["probability"] != d2["probability"]
assert d1["factors"]

i1 = post("/api/predict-irrigation", {
    "crop": "Rice", "crop_age_days": 55, "farm_area": 2, "temperature": 34,
    "humidity": 48, "rainfall": 2, "soil_moisture": 18, "soil_type": "Clay Loam",
    "irrigation_amount": 24, "expected_rainfall": 4, "wind_speed": 3.2,
})
i2 = post("/api/predict-irrigation", {
    "crop": "Rice", "crop_age_days": 55, "farm_area": 2, "temperature": 26,
    "humidity": 70, "rainfall": 12, "soil_moisture": 60, "soil_type": "Clay Loam",
    "irrigation_amount": 24, "expected_rainfall": 8, "wind_speed": 2.0,
})
print("irr dry", i1["irrigation_mm"], i1["irrigation_level"], "wet", i2["irrigation_mm"], i2["irrigation_level"])
assert i1["irrigation_mm"] != i2["irrigation_mm"]

y1 = post("/api/predict-yield", {
    "crop": "Maize", "farm_area": 2, "crop_age_days": 70, "temperature": 29,
    "rainfall": 5, "soil_moisture": 40, "soil_ph": 6.5, "soil_nitrogen": 52,
    "soil_phosphorus": 28, "soil_potassium": 36, "irrigation": 12,
    "disease_risk": "LOW", "previous_yield": 5.1,
})
y2 = post("/api/predict-yield", {
    "crop": "Maize", "farm_area": 2, "crop_age_days": 70, "temperature": 36,
    "rainfall": 1, "soil_moisture": 18, "soil_ph": 5.2, "soil_nitrogen": 18,
    "soil_phosphorus": 10, "soil_potassium": 12, "irrigation": 2,
    "disease_risk": "CRITICAL", "previous_yield": 5.1,
})
print("yield good", y1["yield_t_ha"], y1["yield_category"], "poor", y2["yield_t_ha"], y2["yield_category"])
assert y1["yield_t_ha"] != y2["yield_t_ha"]

normal_alerts = get("/api/alerts")["count"]
sc = post("/api/scenario", {"scenario": "disease"})
print("scenario", sc["scenario"], "label", sc["label"])
disease_alerts = get("/api/alerts")["count"]
print("alerts after disease scenario", disease_alerts, "before", normal_alerts)
dash = get("/api/dashboard")
print("high disease farms", dash["kpis"]["high_disease_risk_farms"])
post("/api/scenario", {"scenario": "normal"})

alerts = get("/api/alerts")["items"]
open_alert = next(a for a in alerts if not a["acknowledged"])
ack = post(f"/api/alerts/{open_alert['id']}/acknowledge")
print("ack", ack)

csv = "crop,temperature,humidity,soil_moisture\nRice,30,70,40\nMaize,28,60,35\n".encode()
boundary = "----CropGuardBound"
body = (
    f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"demo.csv\"\r\nContent-Type: text/csv\r\n\r\n"
).encode() + csv + f"\r\n--{boundary}--\r\n".encode()
up = post("/api/data/upload", data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
print("upload", up["source_type"], up["records"])

bad = fail_post(
    "/api/data/upload",
    data=(
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"bad.txt\"\r\nContent-Type: text/plain\r\n\r\nhello\r\n--{boundary}--\r\n"
    ).encode(),
    headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
)
print("invalid upload", bad[0] if bad else "NOT_REJECTED")
print("OK")
