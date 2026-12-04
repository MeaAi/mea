#!/usr/bin/env python3
"""Download and verify only the preselected PUMP-11 matched control windows."""
import base64,csv,gzip,hashlib,io,json,time,zipfile
from pathlib import Path
from datetime import date,timedelta,datetime,timezone
from urllib.request import Request,urlopen
from urllib.error import HTTPError
PACKED="H4sIAAAAAAAC/5VbXW8btxJ9v8D9JxKwJJe7ZPNkS6rjG1lWLMVx+hIEiYsWaJMicS9w//1dLofzsTtcoUBRsOghxSVnzpyZof/69Pv31fN/n7++fPzy6eV59fnb15fv3/7I//Ht119/PKf/8b8fq9++/f39x+rHy6eXv3/8+19X26fr82ZlGxPXTb9uPAy7tTWrtWlXpv+paVZ/fnr5/NvzlxnedjAM6yauMtxHBW6bcfkehsPyLi/fyeXvrml5M/yDQ+PH5dufHIcfjxtc3wz4FoZNbfuTCSbA0K7N8ClhZcIi3vaIt/4i3sIHm/Fb2hHf1fAjyDgcDj817N8aiX/YPtABtWvTw9Cns1K+V+D92hkcDlPXSxPgRC2dVbdSLuzhAOuHcT8NDF3aP1yw0/DJCloyiDZdWIJPzvN0puVHmyzDBpafGATHx7x8HsLyvgKPacvjx6bhaA2wvLqdtGWfTL4MB3OeH871Zst3Pxob7L7Ny/sKPo4HbnBovXK515vjWRgzWb8D6w+1CdkkI1lb3r+T+P0vwtgcntRwiHC5Pr6abovP8tllMqUM1qF8BYcPV9wSGQWwCFeDDwQUkICMubR6JH9JX6ER0ARf+M00ZfNe8Nv1gdnbcIoNDhswoCiXn+CLfdqyfKjAI6w5whP75N1P6EHgY75f+JDxfm2jw5MNu3w4eVgOZ/haX8G3+arAE4J2OG+f8GOHLbsGh8W77E9WxY9fayN5o13NnVHALRmOq9jZAzmjaXKoyENT7ExsfgIPxCStRg0CD0Seh5nIl3YzbN7icPil9UV8PssIIWMJHvFmgeNcYQb9a7Ontzi0+XAGMzYVuB9DYYkqRvUqju9oO32JWm11N+nsHflvLGev4pMxghemoU1TF3aTbR3NeDSc9TLeGGR9Yyqsz+E2Oy1IBtXHzydOaCaSorLKzW62Z370yMlt8hclpgh8IEoIZfPyKBGeDiSOogiGw26Us9m8vjpzAdA40gL96hK+I8Hgi2CYcNRmf3/1hmb0oAnHIWjCuDAhmY9B1y2aZzLjIFy9kHi6au1+CZ6NnyRV0SRORCyB7+kG+nIDkws+P5GETFLBkchQzVNO6POR5qFtl38gqwCmaVGWCJt43HATQpMLRaNObuxxI0SS5xJP2f/26nzFRVvm/czMTrlghs/78WTdRjMhOSECl+ewaBWP3N5seZDOF9aP59Op6++ZSTuQbWNQH4jxMr5wf/Ier9ibgHvhMa2iaQW8Q82QpFWjaDwBH0kBxXO3uJkIHsiYXIlbiM/UXBK0xkDUrR0NUHMgam6LZKjhk78Goma7mpOhgNus7iD7s5qe2h7kTbV0U72iTbdcfnWUHHdl+enhTPDEDAaJxyjwHNtKLpr0kaplt1LeNSzOBc2v3p3e0Ok0WWPkYdFraf1Xk13ttvecPVH4NEX4yF8heMmzyrAEmFDHRzDnEr8u44s0SXEgKvbM4clqKOUqZF5fPou1Mky3Z0YDMlU4htNRpDhf3Q14SyD4uHqyH1+BOzTnZJ5R0eO7/c9cvmOcoFx9wIcKviedFIr1S2vePT4JJWCJEaNWChD4DoRPDvFO4TUOT7fZUcCwWlQXeIOlgGSXrXqzEm9ZthLGyk39a41FVk7a3JSrUuERbxbSHKuZ5eOTuFlDN9sC3MUKvKOb6iqKluNVHqydDeCpbmCyXdbg0zJD4hQzZdmf3+324mspDzVqmntzEEEFDdmUiBjqcNXu5encPJyEHmy5Ec0NjeCFxjA1i9phCryjkuvoJ3M3QTjcv6XDiaTWXk2/4XzPRRgaUFcMSFIDh2fdi3VU1YBuHkUdo5A+lS0bHY42zCxbUZwTvGESEomtq8B7Wr67tHtIcnpKclyJ0+lIw9IsFh6tRhAcnuJiK6rUM5+5eTqJ4kfDqz7reWVd4Av/lEJI9ROeTpwn8Fw7VG/yoF5vhDAnCjVGKcgwtLGEJnnS6/D8wZ48KFQ/gM+xIFazFxXX4WfE0T5RG+Zs3Wp5Px6KtTmtw6yI++Xt5iBcwJMLaHsR8Ep0bJo6nqSnKt4EvKPCYlc5fIEPVN4KejwS8IgpTorDdjTmhbOJGNpzFTXb/vAzBN/uRHxxhuKR2qW4PZyEcPY8u57v/s2dTOhaSuhUsxf4SFKgAfIc2M0wkbd/2IiSNO3GqPmowEcKGFFvsezfHUSVNnBFrwifu+2VSFo8GVFQ4ssE7gwZZl8v8otZpQ8VWB9q4Uc6chYiHlmGQjzUEKjSbLR6JIfzLp2pCAjCZ4FCXTejKdu72/NrEY8ofjnVgO7umQFZYJ5cEegU5xVwT30iX+kT3ZXtwJU1dA9O0T+HqxM/zBK40i912u453gDLwkF16vKPwrt6IkJzCd5CdWUcquUwAY9ULIlYKI8VvKTxTm+QCjjrPpFyXsD3vBaWmG3s7/q+Ag/Uzx5pdhRl1dUT+UVKBe3S5kEHU3bpmtXC0UD9gHSwWnficEPwXNLWTn53vRcCwHEJM4+IDB+BnUo0h7rZhETkhI5qBx1878TLBT7pLqoFWLWYTROAaj3p1KjIWonviBd8hRfEBGNFdz1oucJ0Qt5RZiqrvD9geANmwzq889Tr8G5/4ibkGm5Nmv0/nUQxvqVivNZFOzCVCmKhhDr9e59Oy52cWIc7KpVbXF7LjSazLGUX1MbsK/CeUqkeS0QLywdK2IIe3jncGGoXNdjjbep4S6maLbErLMEtPUixrWZACDeoatPQjt4zK2vcX4maj2Fag+J6X8WXUn9uZM3vV8ADqYxQ6d4LfCTpE7Ev2VbxuUKISf+l7ZTHPcB1WmxBODhUi8Re2CHW8awvidVmWZ4T8I5q5R3Wyrvq8rnrXYaNWhATeIN9HGOoTiHghxvRlYlc4C7D03lHemjh1d0UPMRDCo2qbBBwT6VRjxWuynbA7g25iRYb79nDoRxOkOJUXjve8mJnT8VO7PLKAgjDZ+1CuaueLsoJ7CFfr98W4YE7DFfPpd7QT/Pv40E0UPC9nS3tHCd0+fH+SoixhprVndbOmeBZAyXndZPoJeCBegN95XUh4iG8W146n/vj8X7/QbQ2qP5R6CdOPvf9g7gER5egveY7HkUVLcN7EFuaFR3P6mO+LlPbNIk6sudh6QgDuQPqq8aP0bGrzAqUegWK8Oqe8NklsoraQHm733BHsFR4gJpSrMIZQ2dyV/QJ4TP1tFxwzC0C4ROLsJXSsMBHDNa5SFDrkNEkg6+4MLXSfuR05GZtiUmN1q5GOJC/45ne0vJQ/WzoG7Tq+QPWcjDNKU6mHhHigUkbLjjmF/awFYUofOEZKupK4CMJULxgWYnicKjUFm9uNfsReCOKmGZx9xFfxMETqmZ5eUmIrJc/16tiUi/axF4rDyAelLMhVeyVFwAC7sh+bDqtpRvIrIDyOdKDzeQDQfgAn1SoFGhC9YGH3UGkepGTqvLJu7eCqckqig/ECj6SDo1Mh06W56TFahYO41gFP2lotewVaV+Bt5T1eOr28dVPh5v9SZT4OqrZUf/OVWewd9ptMby49BOB3nWFkmb46oSIchSDk+IKbAZkb1TYxGc5PJxNJrRk2G0xbCMEMp+gq7pJPD4d7kRBgl6UljqxEw9WJ3gseHgS7NXlNU23tJ0en4PnErN2oHdCDbXE2VrgnsJ7CjhhzPS0si9OAocncaBX0glv6EGDobb37IvF66Iiq/NbcHV58bjR0OMQ1ygVpwkclw9l+UmqfTrvdmL/JlA6rIWD0/n+4T8iRQwUSjDJar0+IzuL4W0N5drkBC0gz77iKBqX6GdR7/Wc3l1f6ONZEWJPH0Qn0tJbY/VpsoB74TRR5YkP4n1sQ39OYJ3WGJ3g2VtjZ5a2AyGvo0CoVa8FvKeSa195vnTenP9RcJ3grSO204pH58N1pUDijMJACJ88K3EVsXU+iMe9hpqQNihnKeAdvSXs8Gpllvt4Kx5+uoYH8HlQIniEiiDrlpco3FbwOjuoy0OORH/cQzJrLs7ErI7UdLek6B5vr4VNW3J/9fW/wAd6chyLQNB65TgJyk+WP1VTeELgeyoFB72rxOF6e6CG10PB/JN3omLSojG5pnJGO5EZsFTRqdZ03ommnqOmHvxAkhOv0r+Zzb6/ur4VFfCOclnNqgS+PAGE4KA+CmUTItaP0YLn5/r+9nBzuvDSrRdanM+I9GdIkf0ZkmZP74/iTwmN5396qIhgxEPuQbV82yrNlKdfNuJPoxx/gK3YE8drr/bT8izQfrj/cP9edFntasVyFbv6+u3j529//vXH88vzx8+fvn75Pf3prJxYtMIKbvnyFCCQ9p9NMeOfvsL2alP+D1XVTZDyOwAA"
BASE="https://data.binance.vision/data/spot/daily/klines"
OUT=Path("out/pump11_controls"); RAW=OUT/"raw"
def get(url,timeout=60):
    req=Request(url,headers={"User-Agent":"PUMP11-control-download/1.0"})
    with urlopen(req,timeout=timeout) as r:return r.read()
def fetch(url,tries=4):
    last=None
    for n in range(tries):
        try:return get(url)
        except HTTPError as e:
            if e.code==404:raise
            last=e;time.sleep(1+n)
        except Exception as e:last=e;time.sleep(1+n)
    raise RuntimeError(str(last))
def main():
    manifest=gzip.decompress(base64.b64decode(PACKED)).decode()
    selected=[r for r in csv.DictReader(io.StringIO(manifest)) if r["status"]=="matched"]
    assert len(selected)==314, len(selected)
    partitions=sorted({(r["pair"],date.fromisoformat(r["control_date"])+timedelta(days=d))
                       for r in selected for d in (-2,-1,0,1)})
    assert len(partitions)==1256,len(partitions)
    rows=[]; failures=[]; total=0; rows_count=0; missing_minutes=0; gaps=0
    for i,(pair,day) in enumerate(partitions,1):
        ds=day.isoformat(); fn=f"{pair}-1m-{ds}.zip"; url=f"{BASE}/{pair}/1m/{fn}"
        try:
            blob=fetch(url); checksum=fetch(url+".CHECKSUM").decode("ascii","replace").strip().split()[0].lower()
            digest=hashlib.sha256(blob).hexdigest()
            if digest!=checksum:raise ValueError("SHA256 mismatch")
            with zipfile.ZipFile(io.BytesIO(blob)) as z:
                members=[n for n in z.namelist() if n.lower().endswith(".csv")]
                if len(members)!=1:raise ValueError(f"expected one CSV member, got {len(members)}")
                if z.testzip():raise ValueError("ZIP CRC error")
                raw=z.read(members[0])
            # Validate kline shape, timestamp alignment/order, OHLC and nonnegative volumes.
            parsed=list(csv.reader(io.StringIO(raw.decode("utf-8-sig"))))
            if not parsed:raise ValueError("empty CSV")
            prev=None; day_rows=0
            for row in parsed:
                if len(row)!=12:raise ValueError(f"unexpected column count {len(row)}")
                ts=int(row[0]); o,h,l,c=map(float,row[1:5]); vol,qvol=map(float,(row[5],row[7]))
                if ts%60000:raise ValueError("unaligned minute timestamp")
                if datetime.fromtimestamp(ts/1000,timezone.utc).date()!=day:raise ValueError("row outside requested UTC day")
                if prev is not None:
                    if ts<=prev:raise ValueError("non-increasing timestamp")
                    if ts-prev>60000:gaps+=(ts-prev)//60000-1
                if not (h>=max(o,c,l) and l<=min(o,c,h)):raise ValueError("invalid OHLC")
                if vol<0 or qvol<0:raise ValueError("negative volume")
                prev=ts;day_rows+=1
            rows_count+=day_rows;missing_minutes+=1440-day_rows
            target=RAW/pair/fn;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(blob)
            total+=len(blob)
            rows.append({"pair":pair,"date":ds,"status":"verified","bytes":len(blob),"sha256":digest,"rows":day_rows})
        except Exception as e:
            failures.append({"pair":pair,"date":ds,"error":str(e)})
            rows.append({"pair":pair,"date":ds,"status":"failed","bytes":0,"error":str(e)})
        if i%50==0:print(f"processed {i}/{len(partitions)}; verified={len(rows)-len(failures)}; failed={len(failures)}",flush=True)
        time.sleep(.025)
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/"control_partition_manifest.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=sorted({k for r in rows for k in r}));w.writeheader();w.writerows(rows)
    summary={"created_utc":datetime.now(timezone.utc).isoformat(),"matched_event_units":len(selected),
      "unique_control_symbol_dates":len(selected),"requested_partitions":len(partitions),
      "verified_archives":len(rows)-len(failures),"failed_archives":len(failures),
      "verified_zip_bytes":total,"verified_zip_mb_decimal":round(total/1e6,3),
      "minute_rows":rows_count,"missing_theoretical_minute_slots":missing_minutes,
      "intra_file_gap_minutes":gaps,"failures":failures,"raw_archives_preserved":True,
      "market_data_scope":"Binance Spot 1m SYMBOLBTC daily klines; control-2 through control+1 UTC"}
    (OUT/"control_download_summary.json").write_text(json.dumps(summary,indent=2))
    print("PUMP11_CONTROL_DOWNLOAD_SUMMARY "+json.dumps(summary,separators=(",",":")),flush=True)
    if failures:raise SystemExit(f"{len(failures)} control partitions failed")
if __name__=="__main__":main()
