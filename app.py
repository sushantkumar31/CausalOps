import sqlite3
from urllib.parse import parse_qs, urlsplit
import json, time, threading, secrets, os
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from api_contract import openapi, page, PAGES, services, exposition
from telemetry import ingest, metrics
from engine import Lab,GRAPH,FAULTS

BASE=Path(__file__).parent
TOKEN=secrets.token_urlsafe(32)

class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(2)

    def reply(self,data,status=200,mime=None):
        html=isinstance(data,bytes)
        body=data if html else json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type',(mime or ('text/html' if html else 'application/json'))+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        host='127.0.0.1:'+str(self.server.server_port)
        return self.headers.get('Host')==host and self.headers.get('Origin','http://'+host)=='http://'+host

    def do_GET(self):
        try:
            return self.read_route()
        except sqlite3.Error:
            return self.reply({"error":"Storage unavailable"},503)

    def read_route(self):
        if not self.allowed():
            return self.reply({'error':'Local only'},403)
        if self.path=='/':
            return self.reply((BASE/'index.html').read_bytes().replace(b'__TOKEN__',TOKEN.encode()))
        if self.path=='/recorded':
            return self.reply((BASE/'docs'/'recorded.html').read_bytes())
        if self.path=='/models':
            from model_registry import MODELS
            return self.reply(dict(models=MODELS, drift='/evaluation/drift', signals='/services'))
        if self.path=='/evaluation/paired':
            files=sorted((BASE/'validation').glob('[0-9]*/summary.json'))
            return self.reply(json.loads(files[-1].read_text()) if files else {})
        if self.path=='/evaluation/drift':
            files=sorted((BASE/'drift_runs').glob('[0-9]*/summary.json'))
            return self.reply(json.loads(files[-1].read_text()) if files else {})
        if self.path=='/openapi.json':
            return self.reply(openapi())
        if self.path=='/evaluation/paired':
            files=sorted((BASE/'validation').glob('[0-9]*/summary.json'))
            return self.reply(json.loads(files[-1].read_text()) if files else {})
        if self.path=='/evaluation/drift':
            files=sorted((BASE/'drift_runs').glob('[0-9]*/summary.json'))
            return self.reply(json.loads(files[-1].read_text()) if files else {})
        if self.path=='/evaluation/multiple':
            files=sorted((BASE/'multi_runs').glob('[0-9]*/summary.json'))
            return self.reply(json.loads(files[-1].read_text()) if files else {})
        if self.path=='/evaluation/http':
            files=sorted((BASE/'experiments').glob('[0-9]*/summary.json'))
            return self.reply(json.loads(files[-1].read_text()) if files else {})
        if self.path=='/evaluation':
            p=BASE/'results.json'
            return self.reply(json.loads(p.read_text()) if p.exists() else {})
        lab=self.server.lab
        with lab.lock:
            if self.path.split('?')[0] in PAGES:
                try:
                    return self.reply(page(lab,self.path))
                except ValueError:
                    return self.reply({'error':'Invalid page'},400)
            if self.path.startswith('/assistant/'):
                from incident_assistant import answer
                parts = urlsplit(self.path)
                try:
                    query = parse_qs(parts.query, max_num_fields=1, strict_parsing=True)
                    if set(query) != {"q"} or len(query["q"]) != 1 or len(query["q"][0]) > 160:
                        raise ValueError()
                except ValueError:
                    return self.reply({"error": "Use one question of up to 160 characters"}, 400)
                key = parts.path.removeprefix('/assistant/')
                row = lab.db.execute('SELECT data FROM incidents WHERE id=?', (key,)).fetchone()
                if row:
                    return self.reply(answer(json.loads(row[0]), query["q"][0]))
                return self.reply({'error':'Unknown incident'}, 404)
            if self.path.startswith('/incidents/'):
                row=lab.db.execute('SELECT data FROM incidents WHERE id=?',(self.path[11:],)).fetchone()
                return self.reply(json.loads(row[0]) if row else {'error':'Unknown incident'},200 if row else 404)
            if self.path=='/services':
                return self.reply(services(lab))
            if self.path=='/prometheus':
                return self.reply(exposition(lab).encode(),mime='text/plain; version=0.0.4')
            if self.path=='/diagnosis':
                return self.reply(lab.diagnosis())
            if self.path=='/state':
                return self.reply(dict(services=services(lab),audit=lab.read('audit',20),alerts=lab.read('alerts',20),paused=lab.paused,diagnosis=lab.diagnosis(),floor=lab.floor,mode='http' if lab.cluster else 'local',graph=GRAPH,scenarios=list(FAULTS),active=list(lab.faults),
                    spans=lab.cache[-150:],incidents=lab.read('incidents',30)))
            if self.path=='/graph':
                return self.reply(GRAPH)
            if self.path=='/metrics':
                return self.reply(metrics(lab.cache[-150:]))
            if self.path.startswith('/traces/'):
                key=self.path[8:]
                found=[r for r in lab.cache if r['trace']==key]
                if not found:
                    old=lab.db.execute("SELECT data FROM spans WHERE json_extract(data,'$.trace')=? ORDER BY id LIMIT 5",(key,)).fetchall()
                    found=[json.loads(r[0]) for r in old]
                return self.reply(found if found else {'error':'Unknown trace'},200 if found else 404)
            if self.path.startswith('/imports/'):
                lab.db.execute('CREATE TABLE IF NOT EXISTS imports(trace TEXT PRIMARY KEY,data TEXT)')
                row=lab.db.execute('SELECT data FROM imports WHERE trace=?',(self.path[9:],)).fetchone()
                return self.reply(json.loads(row[0]) if row else {'error':'Unknown import'},200 if row else 404)
            if self.path in ('/logs','/traces'):
                return self.reply(lab.cache[-150:])
            if self.path.startswith('/health/') and self.path[8:] in GRAPH:
                rows=lab.request(root=self.path[8:])
                return self.reply(rows,200 if rows[-1]['code']==200 else 503)
            if self.path in ('/shop/orders','/shop/users'):
                rows=lab.tick(self.path[6:])
                return self.reply(rows,rows[-1]['code'] or 503)
            if self.path=='/health':
                return self.reply(dict(status='online'))
        return self.reply({'error':'Unknown route'},404)

    def do_POST(self):
        if not self.allowed() or self.headers.get('X-Lab')!=TOKEN:
            try:
                count=int(self.headers.get("Content-Length","0"))
                if 0<count<=8192:
                    self.rfile.read(count)
            except (ValueError,TimeoutError):
                pass
            return self.reply({'error':'Forbidden'},403)
        lab=self.server.lab
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=(8192 if self.path=='/ingest' else 1024):
                return self.reply({'error':'Body limit'},413)
            body=json.loads(self.rfile.read(length))
            with lab.lock:
                if self.path=='/control':
                    if not isinstance(body,dict) or set(body)!={'paused'} or type(body['paused'])!=bool:
                        raise ValueError()
                    lab.paused=body['paused']
                    lab.record('audit','paused' if lab.paused else 'resumed')
                    return self.reply(dict(paused=lab.paused))
                if self.path=='/services':
                    if not isinstance(body,dict) or set(body)!={'service'} or body['service'] not in GRAPH:
                        raise ValueError()
                    name=body['service']
                    lab.db.execute("INSERT OR REPLACE INTO registry VALUES(?,?)",(name,time.time()))
                    lab.record('audit','registered',service=name)
                    return self.reply(services(lab)[name])
                if self.path=='/ingest':
                    result=ingest(lab,body)
                    return self.reply(result,200 if result['duplicate'] else 201)
                if self.path=='/inject':
                    lab.inject(**body)
                    return self.reply({'status':'armed'},201)
                if self.path=='/recover':
                    if not isinstance(body,dict) or type(body.get('approve',False))!=bool:
                        raise ValueError()
                    return self.reply(lab.recover(**body))
        except sqlite3.Error:
            lab.paused=True
            return self.reply({'error':'Storage unavailable. Recovery paused.'},503)
        except (TypeError,ValueError,RecursionError,TimeoutError):
            return self.reply({'error':'Invalid request, expired action or cooldown'},400)
        return self.reply({'error':'Unknown route'},404)

from contextlib import contextmanager

@contextmanager
def runtime():
    from contextlib import nullcontext
    from services import Cluster
    rate=max(.2,min(5,float(os.getenv('RATE','2'))))
    mode=os.getenv('LAB_MODE','http')
    if mode not in ('local','http'):
        raise ValueError("LAB_MODE must be http or local")
    with (Cluster() if mode=='http' else nullcontext()) as cluster:
        lab=Lab(os.getenv('LAB_DB','lab.db'),int(os.getenv('SEED','31')),cluster)
        stop=threading.Event()
        def traffic():
            while not stop.is_set():
                try:
                    lab.tick()
                except sqlite3.Error:
                    lab.paused=True
                    stop.wait(2)
                    continue
                stop.wait(1/(5 if os.getenv('SPIKES') and lab.seq%40<10 else rate))
        worker=threading.Thread(target=traffic,daemon=True)
        worker.start()
        try:
            yield lab
        finally:
            stop.set()
            worker.join()
            lab.db.close()


def serve():
    with HTTPServer(('127.0.0.1',8765),Handler) as server, runtime() as lab:
        server.lab=lab
        print('http://127.0.0.1:8765',flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__=='__main__':
    serve()
