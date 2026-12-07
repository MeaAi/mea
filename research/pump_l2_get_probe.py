import json,urllib.request,urllib.parse
keys=[
"binance_futures/2025-07-09/18/EPTUSDT_orderbook.parquet",
"binance_futures/2025-07-10/07/EPTUSDT_orderbook.parquet",
"binance_futures/2025-07-08/16/ACXUSDT_orderbook.parquet"]
out=[]
for key in keys:
 url="https://api.cryptohftdata.com/download?"+urllib.parse.urlencode({"file":key})
 try:
  req=urllib.request.Request(url,headers={"User-Agent":"PUMP-L2-GET-probe/1.0"})
  with urllib.request.urlopen(req,timeout=60) as r:
   body=r.read()
   out.append({"key":key,"status":r.status,"bytes":len(body),"headers":dict(r.headers)})
 except Exception as e:out.append({"key":key,"error":repr(e),"status":getattr(e,"code",None)})
print(json.dumps(out,indent=2))
open("pump_l2_get_probe.json","w").write(json.dumps(out,indent=2))
