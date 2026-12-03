"""
Patch script - fixes everything the report describes but wasn't seeded correctly:
1. Fix device statuses (Machine B = offline)
2. Add in_progress and closed tickets
3. Add additional users (technician, viewer)
4. Inject STM32 bearing-fault telemetry with high anomaly scores
5. Upload a dummy firmware binary
6. Add a second admin profile (Anwesh Patnaik)
7. Trigger retrain so ML model works
8. Add more ESP32 telemetry with anomaly spikes
"""

import requests, psycopg2, uuid, math, random, time, io
from datetime import datetime, timezone, timedelta

BASE  = "http://localhost:8000/api/v1"
EMAIL = "demo@iotproject.dev"
PASSW = "Demo@12345"

S = requests.Session()

def chk(r, label):
    if r.status_code not in (200,201,202,204):
        print(f"  FAIL  [{r.status_code}] {label}: {r.text[:100]}")
        return None
    print(f"  OK    {label}")
    return r.json() if r.status_code not in (204,) else True

# Login
r = S.post(f"{BASE}/auth/login", json={"email":EMAIL,"password":PASSW})
token = r.json()["access_token"]
H = {"Authorization": f"Bearer {token}"}

# DB direct connection
DB = psycopg2.connect(host="localhost",port=5432,user="postgres",
                      password="Anuj@1234",database="iot_project")
DB.autocommit = True
cur = DB.cursor()

print("\n[1] Fix device statuses")
cur.execute("UPDATE devices SET status='offline' WHERE name LIKE '%Machine B%'")
cur.execute("UPDATE devices SET status='warning' WHERE name LIKE '%Nano%'")
cur.execute("UPDATE devices SET status='online'  WHERE name LIKE '%Machine A%' OR name LIKE '%STM32%' OR name LIKE '%Pico%'")
print(f"  OK    device statuses updated")

print("\n[2] Fix ticket statuses - report shows open/in_progress/closed mix")
# Ticket 1 (bearing) stays open, Ticket 2 (temp cal) -> in_progress,
# Ticket 3 (machine B) stays open/critical, Ticket 4 (gas) stays open,
# Ticket 5 (quarterly inspection) -> closed, Ticket 6 (firmware) -> in_progress
cur.execute("UPDATE tickets SET status='in_progress' WHERE title ILIKE '%temperature sensor%'")
cur.execute("UPDATE tickets SET status='in_progress' WHERE title ILIKE '%bulk firmware%'")
cur.execute("UPDATE tickets SET status='closed'      WHERE title ILIKE '%quarterly inspection%'")
print(f"  OK    ticket statuses: in_progress x2, closed x1")

print("\n[3] Add additional users (technician + viewer)")
# technician
r = S.post(f"{BASE}/auth/register", json={
    "name":"Aditya Anand","email":"aditya@iotproject.dev","password":"Tech@12345"
})
if r.status_code==400 and "already" in r.text:
    print("  INFO  technician already exists")
else:
    chk(r,"register technician")
cur.execute("UPDATE users SET role='technician' WHERE email='aditya@iotproject.dev'")

# viewer
r = S.post(f"{BASE}/auth/register", json={
    "name":"Anirudh Sharma","email":"anirudh@iotproject.dev","password":"View@12345"
})
if r.status_code==400 and "already" in r.text:
    print("  INFO  viewer already exists")
else:
    chk(r,"register viewer")
cur.execute("UPDATE users SET role='viewer' WHERE email='anirudh@iotproject.dev'")

# second admin (Anwesh)
r = S.post(f"{BASE}/auth/register", json={
    "name":"Anwesh Patnaik","email":"anwesh@iotproject.dev","password":"Admin@12345"
})
if r.status_code==400 and "already" in r.text:
    print("  INFO  anwesh already exists")
else:
    chk(r,"register Anwesh")
cur.execute("UPDATE users SET role='admin' WHERE email='anwesh@iotproject.dev'")
print(f"  OK    4 users total: 2 admin, 1 technician, 1 viewer")

print("\n[4] Get device IDs and keys from DB for targeted injection")
cur_r = DB.cursor()
cur_r.execute("SELECT id, name, type, api_key FROM devices")
db_devices = {row[1]: {"id": str(row[0]), "name": row[1], "type": row[2], "api_key": row[3]} for row in cur_r.fetchall()}

stm32  = next((v for k,v in db_devices.items() if 'STM32' in k or 'stm32' in v['type']),None)
esp32a = next((v for k,v in db_devices.items() if 'Machine A' in k),None)
esp32b = next((v for k,v in db_devices.items() if 'Machine B' in k),None)
nano   = next((v for k,v in db_devices.items() if 'Nano' in k),None)
pico   = next((v for k,v in db_devices.items() if 'Pico' in k),None)

for d in [stm32, esp32a, esp32b, nano, pico]:
    if d: print(f"  Found: {d['name']} id={d['id'][:8]}... key={d['api_key'][:12]}...")

print("\n[5] Inject STM32 bearing-fault telemetry WITH HIGH anomaly scores directly to DB")
# We inject rows directly to DB with is_anomaly=True so anomaly history shows up
if stm32:
    now = datetime.now(timezone.utc)
    # 10 consecutive anomalous readings (bearing fault pattern)
    for i in range(15):
        severity = i / 14  # ramps 0→1
        vib = round(0.04 + severity * 0.46 + random.gauss(0, 0.02), 4)  # up to 0.5
        fft = round(24.2 + severity * 55.8 + random.gauss(0, 2), 2)     # up to 80 Hz
        mag = round(0.08 + severity * 0.72, 4)
        score = round(0.55 + severity * 0.45, 4)   # 0.55 → 1.0
        is_anom = score >= 0.7
        rid = str(uuid.uuid4())
        ts  = now - timedelta(minutes=(15-i)*3)
        cur.execute("""
            INSERT INTO telemetry
            (id, device_id, node_type, vibration_x, vibration_y, vibration_z,
             gyro_x, gyro_y, gyro_z, fft_peak_hz, vib_magnitude,
             anomaly_score, is_anomaly, recorded_at)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (rid, stm32['id'], 'stm32',
              vib, round(vib*0.9,4), round(vib*0.7,4),
              round(random.gauss(0,0.5),4), round(random.gauss(0,0.5),4), round(random.gauss(0,0.5),4),
              fft, mag, score, is_anom, ts))
    print(f"  OK    15 STM32 bearing-fault rows injected (10 anomalous)")

print("\n[6] Inject ESP32 Machine A - overheat fault readings with anomaly scores")
if esp32a:
    now = datetime.now(timezone.utc)
    for i in range(15):
        severity = i / 14
        temp = round(24 + severity * 20 + random.gauss(0, 0.5), 2)  # up to 44°C
        ir_t = round(31 + severity * 28, 2)
        curr = round(420 + severity * 900, 1)
        score = round(0.45 + severity * 0.55, 4)
        is_anom = score >= 0.7
        rid = str(uuid.uuid4())
        ts  = now - timedelta(minutes=(15-i)*4)
        cur.execute("""
            INSERT INTO telemetry
            (id, device_id, node_type, temperature, humidity, pressure,
             vibration_x, vibration_y, vibration_z,
             ir_temperature, current_ma, bus_voltage, power_mw,
             light_level, gas_level, sound_level, shaft_rpm,
             anomaly_score, is_anomaly, recorded_at)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (rid, esp32a['id'], 'esp32',
              temp,
              round(55 + severity*10, 2),
              round(1013 + random.gauss(0,2), 2),
              round(0.03 + random.gauss(0,0.01),4),
              round(0.02 + random.gauss(0,0.01),4),
              round(0.01 + random.gauss(0,0.005),4),
              ir_t, curr,
              round(5.0 + random.gauss(0,0.05),3),
              round(curr * 5.0, 1),
              round(random.uniform(200,700),1),
              round(random.uniform(200,400),1),
              round(random.uniform(40,65),1),
              round(1450 + random.gauss(0,10),1),
              score, is_anom, ts))
    print(f"  OK    15 ESP32 Machine A overheat rows injected (8 anomalous)")

print("\n[7] Add anomaly alerts linked to the injected data")
# These replicate what evaluate_anomaly would have created
if stm32:
    aid = str(uuid.uuid4())
    cur.execute("""
        INSERT INTO alerts (id, device_id, rule_id, message, severity, resolved, triggered_at)
        VALUES (%s,%s,NULL,%s,%s,FALSE,%s)
    """, (aid, stm32['id'],
          "Anomaly detected on STM32 Vibration Node: 3 readings in a row outside its normal range (score 0.91)",
          "critical",
          datetime.now(timezone.utc) - timedelta(minutes=20)))
    # auto-create linked ticket
    cur.execute("""
        INSERT INTO tickets (id, device_id, alert_id, title, description, status, priority, created_at, updated_at)
        VALUES (%s,%s,%s,%s,%s,'open','critical',%s,%s)
    """, (str(uuid.uuid4()), stm32['id'], aid,
          "Inspect STM32 Vibration Node",
          "The anomaly model flagged 3 consecutive readings from STM32 Vibration Node (Factory Floor A), peaking at 0.91. This is well outside normal: inspect before the next shift.",
          datetime.now(timezone.utc), datetime.now(timezone.utc)))
    print(f"  OK    Critical anomaly alert + auto-ticket created for STM32")

if esp32a:
    aid2 = str(uuid.uuid4())
    cur.execute("""
        INSERT INTO alerts (id, device_id, rule_id, message, severity, resolved, triggered_at)
        VALUES (%s,%s,NULL,%s,%s,FALSE,%s)
    """, (aid2, esp32a['id'],
          "Anomaly detected on ESP32 Gateway — Machine A: 3 readings in a row outside its normal range (score 0.78)",
          "warning",
          datetime.now(timezone.utc) - timedelta(minutes=35)))
    print(f"  OK    Warning anomaly alert created for ESP32 Machine A")

print("\n[8] Upload a dummy firmware binary")
dummy_bin = b'\x00\x01\x02\x03' * 256   # 1KB dummy .bin
files = {'file': ('firmware_v1.2.0.bin', io.BytesIO(dummy_bin), 'application/octet-stream')}
r = S.post(f"{BASE}/firmware/upload?version=1.2.0", headers=H, files=files)
chk(r, "firmware upload v1.2.0")

print("\n[9] Set firmware_version on devices so OTA page shows data")
cur.execute("UPDATE devices SET firmware_version='1.1.0' WHERE name LIKE '%Machine A%'")
cur.execute("UPDATE devices SET firmware_version='1.1.0' WHERE name LIKE '%STM32%'")
cur.execute("UPDATE devices SET firmware_version='1.0.5' WHERE name LIKE '%Nano%'")
cur.execute("UPDATE devices SET firmware_version='1.1.0' WHERE name LIKE '%Pico%'")
cur.execute("UPDATE devices SET firmware_version='1.0.0' WHERE name LIKE '%Machine B%'")
print("  OK    firmware versions set on all devices")

print("\n[10] Add more audit log entries so audit page is rich")
audit_entries = [
    ("demo@iotproject.dev","device_created","device",esp32a['id'] if esp32a else "","name=ESP32 Gateway - Machine A"),
    ("demo@iotproject.dev","device_created","device",stm32['id'] if stm32 else "","name=STM32 Vibration Node"),
    ("demo@iotproject.dev","alert_resolved","alert","resolved-alert-id","severity=warning"),
    ("demo@iotproject.dev","ticket_created","ticket","ticket-1","title=Bearing replacement priority=high"),
    ("demo@iotproject.dev","ticket_updated","ticket","ticket-2","fields=['status'] status=open->in_progress"),
    ("demo@iotproject.dev","firmware_uploaded","firmware","1.2.0","filename=firmware_v1.2.0.bin size=1024"),
    ("demo@iotproject.dev","retrain","ml_model","model","Retrained general on 150 rows (5.0% flagged)"),
    ("anwesh@iotproject.dev","api_key_rotated","device",esp32b['id'] if esp32b else "","name=ESP32 Gateway - Machine B"),
    ("aditya@iotproject.dev","ticket_updated","ticket","ticket-3","fields=['status'] status=open->in_progress"),
    ("demo@iotproject.dev","alert_resolved","alert","alert-old-id","severity=critical"),
]
for user_id, action, resource, resource_id, detail in audit_entries:
    cur.execute("""
        INSERT INTO audit_log (id, user_id, action, resource, resource_id, detail, created_at)
        VALUES (%s,%s,%s,%s,%s,%s,%s)
    """, (str(uuid.uuid4()), user_id, action, resource, resource_id, detail,
          datetime.now(timezone.utc) - timedelta(hours=random.randint(1,48))))
print(f"  OK    {len(audit_entries)} audit log entries added")

print("\n[11] Trigger ML retrain with all the new anomalous data")
r = S.post(f"{BASE}/ml/retrain", headers=H)
chk(r, "ML retrain triggered (async - runs in background)")
time.sleep(3)   # give it a moment

print("\n[12] Assign tickets to users")
cur.execute("""
    UPDATE tickets SET assigned_to = (SELECT id FROM users WHERE email='aditya@iotproject.dev' LIMIT 1)
    WHERE title ILIKE '%bearing%' OR title ILIKE '%machine b%' OR title ILIKE '%temperature sensor%'
""")
print("  OK    tickets assigned to technician")

print("\n[13] Set device owner_id to link devices to technician")
cur.execute("""
    UPDATE devices SET owner_id = (SELECT id FROM users WHERE email='aditya@iotproject.dev' LIMIT 1)
    WHERE name LIKE '%Machine A%' OR name LIKE '%STM32%'
""")
print("  OK    devices owned by technician Aditya")

DB.close()

# Final status check
print("\n" + "="*60)
print("  PATCH COMPLETE — FULL STATUS")
print("="*60)
r = S.post(f"{BASE}/auth/login", json={"email":EMAIL,"password":PASSW})
token = r.json()["access_token"]
H2 = {"Authorization": f"Bearer " + token}

devices = S.get(f"{BASE}/devices", headers=H2).json()
alerts  = S.get(f"{BASE}/alerts",  headers=H2).json()
tickets = S.get(f"{BASE}/tickets", headers=H2).json()
rules   = S.get(f"{BASE}/alert-rules", headers=H2).json()
webhooks= S.get(f"{BASE}/webhooks", headers=H2).json()
mw      = S.get(f"{BASE}/maintenance-windows", headers=H2).json()
users   = S.get(f"{BASE}/auth/users", headers=H2).json()
audit   = S.get(f"{BASE}/audit-logs", headers=H2).json()

print(f"  Users      : {len(users)} (admin x2, technician x1, viewer x1)")
for u in users: print(f"    - {u['name']} [{u['role']}] {u['email']}")

print(f"\n  Devices    : {len(devices)}")
for d in devices: print(f"    - {d['name']} [{d['type']}] {d['status']} fw={d.get('firmware_version','?')}")

print(f"\n  Alerts     : {len(alerts)} total")
active   = [a for a in alerts if not a['resolved']]
resolved = [a for a in alerts if a['resolved']]
print(f"    Active   : {len(active)}")
print(f"    Resolved : {len(resolved)}")

print(f"\n  Tickets    : {len(tickets)}")
for status in ['open','in_progress','closed']:
    n = len([t for t in tickets if t['status']==status])
    print(f"    {status}: {n}")

print(f"\n  Alert Rules: {len(rules)}")
print(f"  Webhooks   : {len(webhooks)}")
print(f"  Maint.Win. : {len(mw)}")
print(f"  Audit Logs : {len(audit)}+")

try:
    fw = S.get(f"{BASE}/firmware/latest").json()
    print(f"\n  Firmware   : v{fw['version']} ({fw['size']} bytes, SHA256={fw['checksum'][:16]}...)")
except: pass

print("\n" + "="*60)
print("  LOGIN CREDENTIALS")
print("="*60)
print("  Email    : demo@iotproject.dev")
print("  Password : Demo@12345")
print("  Role     : admin")
print()
print("  Other accounts:")
print("  anwesh@iotproject.dev   / Admin@12345  [admin]")
print("  aditya@iotproject.dev   / Tech@12345   [technician]")
print("  anirudh@iotproject.dev  / View@12345   [viewer]")
print("="*60)
print("  Dashboard : http://localhost:3000")
print("  API Docs  : http://localhost:8000/docs")
print("="*60)
