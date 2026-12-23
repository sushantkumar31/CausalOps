"""Five isolated HTTP workers. No public worker ports or external endpoints."""
from tracing_sdk import Tracing
from detectors import rss_bytes
import http.client
import json
import multiprocessing
import os
import secrets
import signal
import threading
import sqlite3
import subprocess
import sys
from pathlib import Path
import time
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer

from engine import observed_event, GRAPH, FAULTS, HTTP_FLOOR_MS
from telemetry import validate_trace

HOST = "127.0.0.1"


def invoke(ports, token, service, route, faults, trace, parent=None):
    # The controller supplies a synthetic caller span for the first HTTP hop.
    context = f"00-{trace}-{parent or uuid.uuid4().hex[:16]}-01"
    client = http.client.HTTPConnection(HOST, ports[service], timeout={"gateway":2.4,"orders":1.8,"inventory":1.2,"users":1.2,"storage":0.6}[service])
    client.started = time.perf_counter()
    try:
        client.request("POST", "/" + route, json.dumps(faults),
                       {"traceparent": context, "X-Worker": token})
        response = client.getresponse()
        rows = validate_trace(json.loads(response.read(16385)), trace, service, context.split('-')[2])
        if response.status != (rows[-1]["code"] or 503):
            raise ValueError("Status mismatch")
        return rows
    except (OSError, http.client.HTTPException, ValueError, TypeError, RecursionError):
        return [dict(service=service, trace=trace, span=uuid.uuid4().hex[:16],
                     parent=parent, event="transport", code=503, ms=round(
                         (time.perf_counter()-client.started)*1000, 3), end=time.time())]
    finally:
        client.close()


class Worker(BaseHTTPRequestHandler):
    disable_nagle_algorithm = True

    def log_message(self, *args):
        pass

    def setup(self):
        super().setup()
        self.connection.settimeout(2)

    def do_POST(self):
        s = self.server
        if self.headers.get("X-Worker") != s.token:
            try:
                size=int(self.headers.get("Content-Length","0"))
                if 0<size<=1024:
                    self.rfile.read(size)
            except (ValueError,TimeoutError):
                pass
            return self.send_error(403)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 1024 or self.path not in ("/users", "/orders"):
                raise ValueError()
            faults = json.loads(self.rfile.read(size))
            if not isinstance(faults, dict):
                raise ValueError()
            for target, spec in faults.items():
                kind, level = spec
                if target not in GRAPH or kind not in FAULTS or type(level)!=int or not 1<=level<=3:
                    raise ValueError()
            version, trace, parent, flags = self.headers.get("traceparent","").split("-")
            if version!="00" or flags!="01" or len(trace)!=32 or len(parent)!=16:
                raise ValueError()
            int(trace + parent, 16)
        except (TypeError, ValueError, RecursionError):
            return self.send_error(400)
        with s.tracing.server(self.headers["traceparent"],s.name) as (span,active):
            self.respond(s,trace,parent,faults,span,active)

    def respond(self,s,trace,parent,faults,span,active):
        start = time.perf_counter()
        cpu = time.process_time()
        route = self.path[1:]
        name = s.name
        children = [route] if name == "gateway" else GRAPH[name]
        rows = []
        for child in children:
            rows.extend(invoke(s.ports,s.token,child,route,faults,trace,span))
        code = 502 if rows and rows[-1]["code"]!=200 else 200

        db_ms = None
        if name=="storage":
            t = time.perf_counter()
            s.db.execute("SELECT stock FROM products WHERE id=1").fetchone()
            db_ms = (time.perf_counter()-t)*1000
        if name in faults:
            kind, level = faults[name]
            if kind=="lock" and name=="storage":
                start_db=time.perf_counter()
                try:
                    s.blocker.execute("BEGIN IMMEDIATE")
                    s.blocker.execute("UPDATE products SET stock=stock WHERE id=1")
                    try:
                        s.db.execute("SELECT stock FROM products").fetchone()
                    except sqlite3.OperationalError as exc:
                        if "locked" not in str(exc):
                            raise
                finally:
                    s.blocker.rollback()
                db_ms=(time.perf_counter()-start_db)*1000
            elif kind=="pool":
                # Hold the entire one-slot demo pool for one bounded checkout.
                with s.pool:
                    if s.pool.acquire(timeout=.01*level):
                        s.pool.release()
            elif kind=="cpu":
                deadline=time.perf_counter()+0.015*level
                while time.perf_counter()<deadline:
                    pass
            elif kind in ("latency","timeout"):
                time.sleep(0.15*level)
            code = 503 if kind=="cpu" else FAULTS[kind]
        elapsed=round((time.perf_counter()-start)*1000,3)
        event=observed_event(code,elapsed,rows[-1:],HTTP_FLOOR_MS)
        rows.append(dict(service=name, trace=trace, span=span, parent=parent,
                         end=time.time(), ms=elapsed,
                         cpu_ms=round((time.process_time()-cpu)*1000,4), db_ms=db_ms,
                         pid=os.getpid(), rss_bytes=rss_bytes(), code=code, event=event))
        if active is not None:
            active.set_attribute("http.response.status_code",code or 503)
            active.set_attribute("causalops.route",route)
            rows[-1]["sdk"]=True
        body = json.dumps(rows).encode()
        self.send_response(code or 503)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run_worker(name, token, pipe):
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    with HTTPServer((HOST,0), Worker) as s:
        s.name, s.token = name, token
        s.tracing=Tracing(name,os.getenv("LAB_OTEL")=="1")
        s.pool=threading.BoundedSemaphore(1)
        if name=="storage":
            uri=f"file:stock-{s.server_port}?mode=memory&cache=shared"
            s.db = sqlite3.connect(uri,uri=True,timeout=.05)
            s.blocker = sqlite3.connect(uri,uri=True,timeout=.05)
            s.db.executescript("CREATE TABLE products(id INTEGER PRIMARY KEY,stock INTEGER);"
                               "INSERT INTO products VALUES(1,42);")
        pipe.send(s.server_port)
        try:
            s.ports = pipe.recv()
            s.timeout = 0.15
            while not pipe.poll():
                s.handle_request()
        except (EOFError, BrokenPipeError, ConnectionResetError):
            pass
        finally:
            s.tracing.close()
            if name=="storage":
                s.blocker.close()
                s.db.close()
            pipe.close()


class Cluster:
    def __init__(self):
        self.token = secrets.token_hex(32)
        self.workers = {}
        self.ports = {}

    def __enter__(self):
        if os.getenv("LAB_OTEL")=="1":
            from opentelemetry.sdk.trace import TracerProvider
        ctx = multiprocessing.get_context("spawn")
        try:
            for name in GRAPH:
                local, remote = ctx.Pipe()
                proc = ctx.Process(target=run_worker, args=(name,self.token,remote), daemon=True)
                proc.start()
                remote.close()
                self.workers[name] = proc, local
            for name, (proc, pipe) in self.workers.items():
                if not pipe.poll(12):
                    raise TimeoutError(f"{name} startup")
                self.ports[name] = pipe.recv()
            for _, pipe in self.workers.values():
                pipe.send(self.ports)
            return self
        except BaseException:
            self.close()
            raise

    @staticmethod
    def active_faults(faults, rng):
        return {n:f[:2] for n,f in faults.items() if f[2]>time.monotonic()
                  and (f[0] not in ("errors","intermittent") or rng.random()<f[1]/4)}
    def request(self, route, root, faults, rng):
        active = self.active_faults(faults, rng)
        rows = invoke(self.ports,self.token,root,route,active,uuid.uuid4().hex)
        rows[-1]["parent"] = None
        return rows

    def verify_recovery(self, target, faults, rng, timeout):
        payload = dict(ports=self.ports, token=self.token, target=target,
                       faults=self.active_faults(faults, rng))
        response = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("recovery_probe.py"))],
            input=json.dumps(payload), capture_output=True, text=True,
            timeout=timeout, check=True,
        )
        rows = json.loads(response.stdout)
        if not rows:
            raise ValueError("Missing verification telemetry")
        return rows

    def close(self):
        for _,pipe in self.workers.values():
            if not pipe.closed:
                try:
                    pipe.send(None)
                except OSError:
                    pass
                pipe.close()
        for proc,_ in self.workers.values():
            proc.join(2)
            if proc.is_alive():
                proc.terminate()
                proc.join(2)
            proc.close()
        self.workers.clear()

    def __exit__(self,*args):
        self.close()
