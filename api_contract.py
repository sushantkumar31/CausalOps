"""Local-only control contract and bounded reporting views."""
import json
import re
import time
from urllib.parse import parse_qs, urlsplit

from engine import GRAPH, FAULTS
from telemetry import metrics

SERVICE={"type":"string","enum":list(GRAPH)}
ID={"type":"string","pattern":"^[a-f0-9]{32}$"}
BOOL={"type":"boolean"}
OBJECT={"type":"object"}
ARRAY={"type":"array","items":OBJECT}


def record(fields,required=None):
    return dict(type="object",properties=fields,required=list(fields) if required is None else required,
                additionalProperties=False)


INPUTS={
    "/inject":record(dict(service=SERVICE,fault=dict(type="string",enum=list(FAULTS)),
                          level=dict(type="integer",minimum=1,maximum=3),
                          duration=dict(type="integer",minimum=1,maximum=120)),["service","fault"]),
    "/recover":record(dict(id=ID,approve=BOOL),["id"]),
    "/control":record(dict(paused=BOOL)),
    "/services":record(dict(service=SERVICE)),
    "/ingest":dict(type="array",minItems=1,maxItems=5,items=dict(type="object",
                    required=["trace","service","span","parent","event","code","ms","end"],
                    properties=dict(trace=ID,service=SERVICE,span=dict(type="string"),
                                    ms=dict(type="number",minimum=0),code=dict(type="integer"))))
}
PAGES={"/audit":"audit","/anomalies":"alerts","/incidents":"incidents"}


def openapi():
    paths={}
    get="/health /health/{service} /state /services /shop/orders /shop/users /diagnosis /metrics /graph /logs /traces /traces/{id} /imports/{id} /incidents /incidents/{id} /assistant/{id} /models /audit /anomalies /evaluation /evaluation/http /evaluation/multiple /evaluation/drift /evaluation/paired /openapi.json"
    for method,names in [("get",get.split()),("post",INPUTS)]:
        for name in names:
            params=[]
            for key in re.findall(r"{(\w+)}",name):
                params.append({"in":"path","name":key,"required":True,"schema":SERVICE if key=="service" else ID})
            if name == "/assistant/{id}":
                params.append(dict(name="q", required=True, schema={"type":"string","maxLength":160},
                                   **{"in":"query"}))
            if name in PAGES:
                for key,maximum,minimum in [("limit",100,1),("offset",1000,0)]:
                    params.append({"in":"query","name":key,"schema":dict(type="integer",minimum=minimum,maximum=maximum)})
            array=method=="get" and (name in PAGES or name.startswith(("/logs","/traces","/imports","/health/","/shop")))
            status="201" if name=="/inject" else "200"
            op=dict(parameters=params,responses={status:dict(description="Successful request",
                    content={"application/json":dict(schema=ARRAY if array else OBJECT)}),
                    "default":dict(description="Request denied, invalid input or unavailable service")})
            if method=="post":
                op.update(security=[{"session":[]}],requestBody=dict(required=True,
                          content={"application/json":dict(schema=INPUTS[name])}))
                if name=="/ingest":
                    op["responses"]["201"]=dict(description="Trace stored")
            paths.setdefault(name,{})[method]=op
    for url,mime in [("/prometheus","text/plain"),("/recorded","text/html")]:
        paths[url]={"get":{"responses":{"200":{"description":"Local view","content":{mime:{"schema":{"type":"string"}}}}}}}
    return dict(openapi="3.1.0",info=dict(title="CausalOps local lab",version="1.3.0"),
                components=dict(securitySchemes={"session":{"type":"apiKey","in":"header","name":"X-Lab"}}),
                paths=paths)


def page(lab,url):
    parts=urlsplit(url)
    args=parse_qs(parts.query,strict_parsing=True,max_num_fields=2,keep_blank_values=True)
    if set(args)-{"limit","offset"} or any(len(v)!=1 for v in args.values()):
        raise ValueError()
    limit=int(args.get("limit",[50])[0])
    offset=int(args.get("offset",[0])[0])
    if not (1<=limit<=100 and 0<=offset<=1000):
        raise ValueError()
    table=PAGES[parts.path]
    return [json.loads(row[0]) for row in lab.db.execute(
        f"SELECT data FROM {table} ORDER BY rowid DESC LIMIT ? OFFSET ?",(limit,offset))]


def services(lab):
    data=metrics(lab.cache[-150:])
    result={}
    for name,stamp in lab.db.execute("SELECT name,registered FROM registry"):
        row=next((r for r in reversed(lab.cache) if r["service"]==name),{})
        result[name]=dict(registered=stamp,last_seen=row.get("end"),code=row.get("code"),
                          rss_bytes=row.get("rss_bytes"),dependencies=GRAPH[name],
                          monitor=lab.monitors[name].latest,metrics=data.get(name,{}))
    return result


def exposition(lab):
    lines=[]
    for name,data in services(lab).items():
        for k,v in dict(**data["metrics"],rss_bytes=data["rss_bytes"]).items():
            if v is not None:
                lines.append(f'causalops_window_{k}{{service="{name}"}} {v}')
    return "\n".join(lines)+"\n"
