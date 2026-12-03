"""
Full demo seed script — pure HTTP API calls only.
Creates one admin account + every feature populated so every page works.
"""
import math, random, uuid, sys
import requests
from datetime import datetime, timezone, timedelta

BASE   = "http://localhost:8000/api/v1"
EMAIL  = "demo@iotproject.dev"
PASSW  = "Demo@12345"
NAME   = "Anuj Tiwari"

S = requests.Session()

def chk(r, label):
    if r.status_code not in (200, 201):
        print(f"  FAIL  [{r.status_code}] {label}: {r.text[:120]}")
        return None
    print(f"  OK    {label}")
    return r.json()

# ── 1. Register ───────────────────────────────────────────────────────────────
print("\n[1] Register account")
r = S.post(f"{BASE}/auth/register", json={"name": NAME, "email": EMAIL, "password": PASSW})
if r.status_code == 400 and "already" in r.text:
    print("  INFO  already exists")
else:
    chk(r, "register")

# ── 2. Login ──────────────────────────────────────────────────────────────────
print("\n[2] Login")
r = S.post(f"{BASE}/auth/login", json={"email": EMAIL, "password": PASSW})
data = chk(r, "login")
if not data: sys.exit(1)
H = {"Authorization": f"Bearer {data['access_token']}"}

# ── 3. Promote to admin via DB ────────────────────────────────────────────────
print("\n[3] Promote to admin")
import psycopg2
conn = psycopg2.connect(host="localhost", port=5432,
                        user="postgres", password="Anuj@1234",
                        database="iot_project")
conn.autocommit = True
cur = conn.cursor()
cur.execute("UPDATE users SET role='admin' WHERE email=%s", (EMAIL,))
print(f"  OK    {cur.rowcount} row(s) updated → role=admin")
conn.close()

# Re-login for fresh admin token
r = S.post(f"{BASE}/auth/login", json={"email": EMAIL, "password": PASSW})
data = chk(r, "re-login (admin)")
if not data: sys.exit(1)
H = {"Authorization": f"Bearer {data['access_token']}"}

# ── 4. Register 5 devices ────────────────────────────────────────────────────
print("\n[4] Register devices")
DEVICES = [
    {"name":"ESP32 Gateway — Machine A",  "location":"Factory Floor A","type":"esp32",  "status":"online"},
    {"name":"STM32 Vibration Node",       "location":"Factory Floor A","type":"stm32",  "status":"online"},
    {"name":"Arduino Nano Aux Sensor",    "location":"Factory Floor B","type":"nano",   "status":"warning"},
    {"name":"Raspberry Pi Pico 2W",       "location":"Rooftop Unit",   "type":"pico_w", "status":"online"},
    {"name":"ESP32 Gateway — Machine B",  "location":"Factory Floor B","type":"esp32",  "status":"offline"},
]
dev_ids, dev_keys = [], []
for d in DEVICES:
    r = S.post(f"{BASE}/devices", headers=H, json=d)
    j = chk(r, f"device: {d['name']}")
    if j:
        dev_ids.append(j["id"])
        dev_keys.append(j["api_key"])

# ── 5. Tags ───────────────────────────────────────────────────────────────────
print("\n[5] Add tags")
TAGS = {
    0: ["production","floor-a","esp32","critical"],
    1: ["production","floor-a","stm32","vibration"],
    2: ["floor-b","nano","auxiliary"],
    3: ["rooftop","pico","ambient"],
    4: ["floor-b","esp32","offline","maintenance"],
}
for i, did in enumerate(dev_ids):
    for tag in TAGS.get(i, []):
        r = S.post(f"{BASE}/devices/{did}/tags", headers=H, json={"tag": tag})
        if r.status_code in (200,201):
            print(f"  OK    tag '{tag}' → device {i+1}")

# ── 6. Telemetry (25 readings per device) ────────────────────────────────────
print("\n[6] Ingest telemetry")

def esp32_r(i):
    return {"node_type":"esp32","temperature":round(24+6*math.sin(i*.3)+random.gauss(0,.5),2),
            "humidity":round(55+8*math.sin(i*.2)+random.gauss(0,1),2),
            "pressure":round(1013+random.gauss(0,2),2),
            "vibration_x":round(0.03+random.gauss(0,.01),4),
            "vibration_y":round(0.02+random.gauss(0,.01),4),
            "vibration_z":round(0.01+random.gauss(0,.005),4),
            "light_level":round(random.uniform(200,700),1),
            "sound_level":round(random.uniform(40,65),1),
            "gas_level":round(random.uniform(200,450),1),"gas_alert":False,
            "current_ma":round(random.uniform(800,1200),1),
            "bus_voltage":round(random.uniform(4.8,5.2),3),
            "shaft_rpm":round(random.uniform(1400,1600),1)}

def stm32_r(i):
    spike = 0.35 if i > 15 else 0
    return {"node_type":"stm32",
            "vibration_x":round(0.04+spike+random.gauss(0,.02),4),
            "vibration_y":round(0.03+random.gauss(0,.01),4),
            "vibration_z":round(0.02+random.gauss(0,.01),4),
            "gyro_x":round(random.gauss(0,.5),4),"gyro_y":round(random.gauss(0,.5),4),
            "gyro_z":round(random.gauss(0,.5),4),
            "fft_peak_hz":round(50+(25 if i>15 else 0)+random.gauss(0,2),2),
            "vib_magnitude":round(0.05+(0.4 if i>15 else 0)+random.gauss(0,.01),4)}

def nano_r(i):
    return {"node_type":"nano","temperature":round(26+random.gauss(0,1),2),
            "humidity":round(60+random.gauss(0,3),2),"pressure":round(1012+random.gauss(0,1),2),
            "light_level":round(random.uniform(100,500),1),
            "moisture_level":round(random.uniform(20,80),1),"water_detected":False}

def pico_r(i):
    return {"node_type":"pico_w",
            "temperature":round(22+3*math.sin(i*.15)+random.gauss(0,.3),2),
            "humidity":round(48+5*math.sin(i*.1)+random.gauss(0,1),2),
            "pressure":round(1011+random.gauss(0,1.5),2),
            "light_level":round(random.uniform(300,900),1)}

GENS = [esp32_r, stm32_r, nano_r, pico_r, esp32_r]

for idx, (did, key) in enumerate(zip(dev_ids, dev_keys)):
    sent = 0
    for i in range(25):
        payload = GENS[idx](i)
        payload["device_id"] = did   # required by TelemetryIngest schema
        r = S.post(f"{BASE}/telemetry", headers={"X-API-Key": key}, json=payload)
        if r.status_code in (200,201): sent += 1
    print(f"  OK    {sent}/25 readings → device {idx+1}")

# ── 7. Alert rules ────────────────────────────────────────────────────────────
print("\n[7] Create alert rules")
RULES = [
    {"metric":"temperature",  "condition":"gt","threshold":35.0,"severity":"warning"},
    {"metric":"vibration_x",  "condition":"gt","threshold":0.25,"severity":"critical"},
    {"metric":"gas_level",    "condition":"gt","threshold":500, "severity":"warning"},
    {"metric":"humidity",     "condition":"gt","threshold":80.0,"severity":"info"},
    {"metric":"fft_peak_hz",  "condition":"gt","threshold":70.0,"severity":"critical"},
    {"metric":"current_ma",   "condition":"gt","threshold":1500,"severity":"warning"},
]
rule_ids = []
for rule in RULES:
    if not dev_ids: break
    r = S.post(f"{BASE}/alert-rules", headers=H,
               json={**rule, "device_id": dev_ids[0]})
    j = chk(r, f"rule: {rule['metric']} {rule['condition']} {rule['threshold']}")
    if j: rule_ids.append(j["id"])

# ── 8. Inject alerts directly via DB ─────────────────────────────────────────
print("\n[8] Create demo alerts (direct DB)")
conn = psycopg2.connect(host="localhost", port=5432,
                        user="postgres", password="Anuj@1234",
                        database="iot_project")
conn.autocommit = True
cur = conn.cursor()

ALERTS = [
    (dev_ids[0], "Temperature spike detected: 38.4°C on ESP32 Machine A (threshold 35°C)", "warning",  False),
    (dev_ids[1], "High vibration anomaly on STM32 node — early bearing wear suspected",     "critical", False),
    (dev_ids[2], "Humidity above threshold: 83% on Arduino Nano sensor",                   "info",     False),
    (dev_ids[0], "Anomaly model: unusual reading pattern — score 0.78",                    "warning",  False),
    (dev_ids[3], "Gas level elevated: 520 ppm — above safe threshold",                     "warning",  True),
    (dev_ids[1], "FFT peak frequency shifted: 80Hz (normal 50Hz)",                         "critical", True),
] if len(dev_ids) >= 4 else []

alert_ids = []
now = datetime.now(timezone.utc)
for i, (did, msg, sev, resolved) in enumerate(ALERTS):
    aid = str(uuid.uuid4())
    cur.execute("""
        INSERT INTO alerts (id, device_id, rule_id, message, severity, resolved, triggered_at)
        VALUES (%s,%s,%s,%s,%s,%s,%s)
    """, (aid, did, None, msg, sev, resolved, now - timedelta(hours=i+1)))
    alert_ids.append(aid)
    print(f"  OK    alert [{sev}] {msg[:55]}…")

conn.close()

# ── 9. Tickets ────────────────────────────────────────────────────────────────
print("\n[9] Create tickets")
TICKETS = [
    {"title":"Bearing replacement — STM32 vibration node",
     "description":"FFT peak shifted from 50Hz to 80Hz over 10 readings. Consistent with early bearing wear. Schedule replacement in next maintenance window. Parts ordered.",
     "status":"open","priority":"high"},
    {"title":"Temperature sensor calibration — ESP32 Machine A",
     "description":"BME280 reading 2–3°C above reference thermometer. Recalibrate sensor or replace. This is causing false-positive alert rule triggers.",
     "status":"in_progress","priority":"medium"},
    {"title":"Machine B ESP32 offline — investigate connectivity",
     "description":"Device has not reported in 8 hours. Check Wi-Fi credentials, power supply and antenna. Firmware v1.1.0 known Wi-Fi stability issue — consider upgrade to v1.2.0.",
     "status":"open","priority":"critical"},
    {"title":"Gas sensor threshold review",
     "description":"MQ-2 sensor triggering at 520ppm. Review whether 500ppm threshold is appropriate for this area of the factory. Consult safety officer.",
     "status":"open","priority":"low"},
    {"title":"Quarterly inspection complete — Pico 2W rooftop",
     "description":"All sensors within calibration. Firmware updated to v1.2.0. Housing cleaned and resealed. Next inspection due in 90 days.",
     "status":"closed","priority":"low"},
    {"title":"Bulk firmware update — all Floor A devices",
     "description":"Deploy firmware v1.2.0 to all Floor A tagged devices. Fixes Wi-Fi reconnect bug and improves vibration sampling accuracy.",
     "status":"in_progress","priority":"medium"},
]
for i, t in enumerate(TICKETS):
    payload = {**t}
    if dev_ids and i < len(dev_ids): payload["device_id"] = dev_ids[i % len(dev_ids)]
    if alert_ids and i < len(alert_ids): payload["alert_id"] = alert_ids[i]
    r = S.post(f"{BASE}/tickets", headers=H, json=payload)
    chk(r, f"ticket [{t['priority']}]: {t['title'][:50]}")

# ── 10. Webhooks ──────────────────────────────────────────────────────────────
print("\n[10] Create webhooks")
WEBHOOKS = [
    {"name":"Slack — Critical Alerts",     "url":"https://hooks.slack.com/services/T000/B000/demo_placeholder_key", "enabled":True},
    {"name":"Discord — Operations Team",   "url":"https://discord.com/api/webhooks/000000/demo_placeholder_token",  "enabled":True},
    {"name":"Teams — Maintenance Channel", "url":"https://outlook.office.com/webhook/demo/IncomingWebhook/placeholder","enabled":False},
]
for wh in WEBHOOKS:
    r = S.post(f"{BASE}/webhooks", headers=H, json=wh)
    chk(r, f"webhook: {wh['name']}")

# ── 11. Maintenance windows ───────────────────────────────────────────────────
print("\n[11] Create maintenance windows")
now = datetime.now(timezone.utc)
WINDOWS = [
    {"label":"Weekly scheduled downtime — Floor A",
     "start_at":(now+timedelta(days=2)).isoformat(),
     "end_at":(now+timedelta(days=2,hours=4)).isoformat(),
     "suppress_alerts":True,
     "device_id": dev_ids[0] if dev_ids else None},
    {"label":"Quarterly full-factory inspection",
     "start_at":(now+timedelta(days=14)).isoformat(),
     "end_at":(now+timedelta(days=15)).isoformat(),
     "suppress_alerts":True},
    {"label":"Machine B repair window",
     "start_at":(now+timedelta(hours=2)).isoformat(),
     "end_at":(now+timedelta(hours=6)).isoformat(),
     "suppress_alerts":True,
     "device_id": dev_ids[4] if len(dev_ids)>4 else None},
]
for w in WINDOWS:
    w2 = {k:v for k,v in w.items() if v is not None}
    r = S.post(f"{BASE}/maintenance-windows", headers=H, json=w2)
    chk(r, f"maintenance window: {w['label']}")

# ── 12. Start live demo feed ──────────────────────────────────────────────────
print("\n[12] Start live demo feed")
r = S.post(f"{BASE}/demo/start", headers=H)
j = chk(r, "demo/start — live readings every 5 sec")
if j: print(f"  INFO  demo device_id={j.get('device_id')}")

# ── Done ──────────────────────────────────────────────────────────────────────
print("\n" + "="*60)
print("  DEMO ACCOUNT READY — LOGIN NOW")
print("="*60)
print(f"  Dashboard  : http://localhost:3000")
print(f"  API Docs   : http://localhost:8000/docs")
print(f"  Email      : {EMAIL}")
print(f"  Password   : {PASSW}")
print(f"  Role       : admin  (full access to every page/feature)")
print("="*60)
print(f"  Devices    : {len(dev_ids)} (ESP32 x2, STM32, Nano, Pico 2W)")
print(f"  Telemetry  : {len(dev_ids)*25} rows ingested")
print(f"  Alerts     : {len(ALERTS)} (4 active, 2 resolved)")
print(f"  Alert Rules: {len(rule_ids)}")
print(f"  Tickets    : {len(TICKETS)} (open/in_progress/closed/critical)")
print(f"  Webhooks   : {len(WEBHOOKS)}")
print(f"  Maint.Win. : {len(WINDOWS)}")
print(f"  Live feed  : Demo Node updating every 5 seconds")
print("="*60)
