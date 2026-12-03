import os, time, csv, io, re
from typing import Any
import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

BASE = "https://fonfiyat.com.tr"
CACHE_TTL = 3600
cache: dict[str, tuple[float, Any]] = {}

app = FastAPI(title="Fon Radar - TEFAS")
app.mount("/static", StaticFiles(directory="static"), name="static")

async def cached_get(key: str, url: str):
    now = time.time()
    if key in cache and now - cache[key][0] < CACHE_TTL:
        return cache[key][1], True
    try:
        async with httpx.AsyncClient(timeout=25, headers={"User-Agent":"FonRadar/1.0 (personal research app)"}) as client:
            r = await client.get(url)
            r.raise_for_status()
            ctype = r.headers.get("content-type", "")
            data = r.json() if "json" in ctype or url.endswith(".json") else r.text
    except Exception as e:
        if key in cache:
            return cache[key][1], True
        raise HTTPException(502, f"Veri sağlayıcısına ulaşılamadı: {type(e).__name__}")
    cache[key] = (now, data)
    return data, False

@app.get("/")
async def home():
    return FileResponse("static/index.html")

@app.get("/api/health")
async def health():
    return {"ok": True, "provider": "fonfiyat.com.tr / TEFAS", "cache_ttl_seconds": CACHE_TTL}

@app.get("/api/funds")
async def funds(tip: str = Query("YAT", pattern="^(YAT|EMK|all)$")):
    data, hit = await cached_get("funds:"+tip, f"{BASE}/v1/funds.json?tip={tip}")
    if not isinstance(data, list):
        raise HTTPException(502, "Fon listesi beklenen formatta gelmedi.")
    return JSONResponse({"data": data, "cached": hit, "provider": "fonfiyat.com.tr / TEFAS"})

@app.get("/api/fund/{code}/history")
async def history(code: str, period: str = "1y"):
    code = code.upper()
    if not re.fullmatch(r"[A-Z0-9]{2,10}", code):
        raise HTTPException(400, "Geçersiz fon kodu.")
    from_map = {"1m":"1 month","3m":"3 months","6m":"6 months","1y":"1 year","3y":"3 years","5y":"5 years"}
    if period not in from_map:
        raise HTTPException(400, "Geçersiz dönem.")
    # Use a conservative date range; provider documents CSV history endpoint.
    import datetime
    days = {"1m":45,"3m":110,"6m":210,"1y":390,"3y":1120,"5y":1850}[period]
    start = (datetime.date.today() - datetime.timedelta(days=days)).isoformat()
    key = f"history:{code}:{period}"
    url = f"{BASE}/v1/funds/{code}/history.csv?from={start}"
    raw, hit = await cached_get(key, url)
    try:
        sample = raw[:2048]
        delimiter = ";" if sample.count(";") > sample.count(",") else ","
        rows = list(csv.DictReader(io.StringIO(raw), delimiter=delimiter))
        points=[]
        for row in rows:
            low={str(k).strip().lower():v for k,v in row.items() if k is not None}
            datev = next((low[k] for k in low if "tarih" in k or "date" in k), None)
            pricev = next((low[k] for k in low if "fiyat" in k or "price" in k or "nav" in k), None)
            if datev and pricev:
                try:
                    price=float(str(pricev).replace(".","").replace(",",".") if "," in str(pricev) else pricev)
                    points.append({"date":datev,"price":price})
                except: pass
        if not points:
            # Try headerless/alternative CSV layout
            for line in raw.splitlines():
                parts=line.strip().split(delimiter)
                if len(parts)>=2:
                    try:
                        p=float(parts[1].replace(",","."))
                        points.append({"date":parts[0],"price":p})
                    except: pass
        return {"code":code,"period":period,"points":points,"cached":hit,"provider":"fonfiyat.com.tr / TEFAS"}
    except Exception:
        raise HTTPException(502, "Geçmiş fiyat CSV verisi çözümlenemedi.")

@app.get("/api/fund/{code}")
async def fund_detail(code: str):
    code=code.upper()
    if not re.fullmatch(r"[A-Z0-9]{2,10}", code):
        raise HTTPException(400, "Geçersiz fon kodu.")
    data, hit = await cached_get("fund:"+code, f"{BASE}/v1/funds/{code}.json")
    return {"data":data,"cached":hit,"provider":"fonfiyat.com.tr / TEFAS"}
