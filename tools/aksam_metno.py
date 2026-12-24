#!/usr/bin/env python3
"""aksam_hava.py'yi Open-Meteo yerine MET Norway (api.met.no) verisiyle çalıştırır (Open-Meteo 429 / günlük sınır yedeği).
Kullanım: python3 tools/aksam_metno.py <aksam_hava.py argümanları>  (ör. --cikti /tmp/aksam --sadece-kare)"""
import sys, os, json, datetime as dt, urllib.request, runpy
from zoneinfo import ZoneInfo
TZ = ZoneInfo("Europe/Istanbul")
UA = {"User-Agent": "ikizce-videolar/1.0 github.com/tepehanmesut1998-a11y"}
REPO = os.path.dirname(os.path.abspath(__file__))  # tools/
sys.path.insert(0, REPO)

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
        return json.load(r)

def wmo(sym, fog):
    s = sym.split("_")[0]
    if fog >= 50 or s == "fog": return 45
    if "thunder" in s: return 95
    if "snow" in s and "sleet" not in s:
        return 75 if s.startswith("heavy") else (71 if s.startswith("light") else 73)
    if "sleet" in s: return 67 if s.startswith("heavy") else 66
    if "rain" in s:
        if "showers" in s: return 82 if s.startswith("heavy") else (80 if s.startswith("light") else 81)
        return 65 if s.startswith("heavy") else (61 if s.startswith("light") else 63)
    return {"clearsky": 0, "fair": 1, "partlycloudy": 2, "cloudy": 3}.get(s, 3)

def point(lat, lon, day):
    d = get(f"https://api.met.no/weatherapi/locationforecast/2.0/complete?lat={lat}&lon={lon}")
    rows = {}
    for t in d["properties"]["timeseries"]:
        tt = dt.datetime.fromisoformat(t["time"].replace("Z", "+00:00")).astimezone(TZ)
        i = int(((tt.date() - day).days) * 24 + tt.hour)
        if "next_1_hours" not in t["data"]: continue  # yalnız saatlik kısım
        inst = t["data"]["instant"]["details"]; n1 = t["data"]["next_1_hours"]
        mm = n1["details"].get("precipitation_amount", 0.0); sym = n1["summary"]["symbol_code"]
        code = wmo(sym, inst.get("fog_area_fraction", 0) or 0)
        kar = mm * 0.7 if code in (71, 73, 75) else (mm * 0.35 if code in (66, 67) else 0.0)
        rows[i] = dict(temperature_2m=inst["air_temperature"], apparent_temperature=inst.get("apparent_air_temperature", inst["air_temperature"]),
                       weather_code=code, precipitation=mm, snowfall=kar, cloud_cover=inst.get("cloud_area_fraction", 0),
                       wind_speed_10m=inst.get("wind_speed", 0) * 3.6)
    ks = sorted(rows); hourly = {k: [] for k in rows[ks[0]]}; hourly["time"] = []
    for i in range(72):
        j = min(ks, key=lambda k: abs(k - i)) if i not in rows else i  # eksik saatleri en yakınla doldur
        for k, v in rows[j].items(): hourly[k].append(v)
        hourly["time"].append((dt.datetime.combine(day, dt.time()) + dt.timedelta(hours=i)).isoformat(timespec="minutes"))
    sr, ss = [], []
    for k in range(3):
        g = get(f"https://api.met.no/weatherapi/sunrise/3.0/sun?lat={lat}&lon={lon}&date={day + dt.timedelta(days=k)}&offset=+03:00")
        sr.append(g["properties"]["sunrise"]["time"][:16]); ss.append(g["properties"]["sunset"]["time"][:16])
    print(f"[met.no] {lat},{lon}: saatlik {ks[0]}..{ks[-1]}", file=sys.stderr)
    return dict(hourly=hourly, daily=dict(sunrise=sr, sunset=ss))

import aksam_hava as A
def fetch(day):
    return [point(*A.IKIZCE, day), point(*A.MALATYA, day)], None
A.fetch = fetch
import re
_plan = A.plan
def plan(*a, **k):
    Pl = _plan(*a, **k)
    def fix(s):  # MGM uyarısı doğrulanmadı: uyarıyı Meteoroloji'ye atfetme
        s = re.sub(r"Meteoroloji'den (.+?) uyarısı var\.", lambda m: m.group(1)[:1].upper() + m.group(1)[1:] + " riski var.", s)
        s = s.replace("Meteoroloji'den kayda değer bir uyarı yok", "Kayda değer bir hava riski görünmüyor")
        return s
    Pl["lines"] = [fix(x) for x in Pl["lines"]]
    return Pl
A.plan = plan
sys.argv = ["aksam_hava.py"] + sys.argv[1:]
A.main()
