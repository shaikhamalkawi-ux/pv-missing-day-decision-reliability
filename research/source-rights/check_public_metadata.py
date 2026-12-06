"""Read public record metadata only; no datasets or private manuscript contents."""
import datetime,hashlib,json,urllib.request,urllib.error
from pathlib import Path
out={}
for record in ("18316996","18317131"):
    doi="10.5281/zenodo."+record
    for service,url in [("zenodo","https://zenodo.org/api/records/"+record),("datacite","https://api.datacite.org/dois/"+doi)]:
        key=record+"_"+service
        entry={"request_url":url,"requested_doi":doi,"utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}
        try:
            req=urllib.request.Request(url,headers={"Accept":"application/json","User-Agent":"PVDecisionLab-public-source-metadata-audit/1.0"})
            with urllib.request.urlopen(req,timeout=18) as r:
                data=r.read(2_000_001)
                entry.update(http_status=r.status,final_url=r.url,response_sha256=hashlib.sha256(data).hexdigest(),bytes=len(data))
            if len(data)>2_000_000: raise ValueError("Response exceeded limit")
            j=json.loads(data)
            if service=="zenodo":
                m=j.get("metadata",{})
                entry.update(record_id=j.get("id"),doi=m.get("doi") or j.get("doi"),title=m.get("title"),version=m.get("version"),license=m.get("license"),rights=m.get("rights"),files=[{"key":f.get("key"),"checksum":f.get("checksum"),"size":f.get("size")} for f in j.get("files",[])])
            else:
                m=j["data"]["attributes"]
                entry.update(doi=m.get("doi"),titles=m.get("titles"),version=m.get("version"),rightsList=m.get("rightsList"))
            entry["identity_match"]=str(entry.get("doi","")).lower()==doi.lower()
        except Exception as e:entry["error"]=type(e).__name__+": "+str(e)
        out[key]=entry
Path("PUBLIC_SOURCE_RIGHTS_METADATA.json").write_text(json.dumps(out,indent=2,ensure_ascii=False)+"\n")
print(json.dumps(out,indent=2,ensure_ascii=False))
