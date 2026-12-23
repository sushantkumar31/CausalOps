import json, sqlite3, statistics, time, uuid, random
from detectors import Monitor
from threading import RLock

GRAPH = dict(gateway=['users','orders'], users=['storage'], orders=['inventory'], inventory=['storage'], storage=[])
FAULTS = dict(latency=200, unavailable=503, errors=500, lock=409, pool=503,
              timeout=504, cpu=200, memory=507, config=500, cascade=502,
              intermittent=500, missing=0)
WEIGHTS = dict(A=3,D=3,T=1,L=4,H=1)
FLOW = ['Healthy','Anomaly detected','Incident opened','Diagnosis in progress',
        'Root causes ranked','Recovery proposed','Awaiting approval',
        'Recovery executing','Recovery verification','Resolved']

def observed_event(code, elapsed_ms, children, floor):
    """Infer origin strictly from response and immediate child observations."""
    if not code:
        return None
    dependency = any(c["code"] != 200 for c in children)
    own_ms = elapsed_ms - sum(c["ms"] for c in children)
    if (code != 200 and not (code == 502 and dependency)) or own_ms > floor:
        return "local"
    if dependency or any(c["ms"] > floor for c in children):
        return "dependency"
    return "ok"


def ancestors(node, graph):
    found=set()
    todo=[node]
    while todo:
        n=todo.pop()
        for parent,children in graph.items():
            if n in children and parent not in found and parent!=node:
                found.add(parent)
                todo.append(parent)
    return found

HTTP_FLOOR_MS = 100

def detect(rows, history, floor=25):
    bad={}
    for r in rows:
        sample=[s['ms'] for s in history if s['service']==r['service'] and s['code']==200][-30:]
        mid=statistics.median(sample or [0])
        mad=statistics.median([abs(x-mid) for x in sample] or [0])
        limit=max(floor,mid+6*1.4826*mad)
        if r['code']!=200 or r['ms']>limit:
            bad[r['service']]=dict(r,limit=round(limit,2))
    return bad

def rank(bad, prior=None, weights=WEIGHTS, graph=GRAPH):
    out=[]
    for n,r in bad.items():
        e=dict(A=1 if r['code']!=200 else min(1,r['ms']/100),
               D=len(ancestors(n,graph)&bad.keys())/max(1,len(bad)-1),
               T=float(r['end']==min(x['end'] for x in bad.values())),
               L=float(r['event']=='local') if r.get('event') else None,
               H=prior.get(n,0) if prior else None)
        total=sum(weights[k] for k,v in e.items() if v is not None)
        if total:
            score=sum(weights[k]*v for k,v in e.items() if v is not None)/total
            out.append(dict(service=n,score=round(score,4),evidence=e))
    return sorted(out,key=lambda x:-x['score'])

def transition(i,state):
    old=i['state']
    if state!='Escalated' and (old not in FLOW or FLOW.index(state)!=FLOW.index(old)+1):
        raise ValueError('Invalid transition')
    if old in ('Resolved','Escalated'):
        raise ValueError('Closed')
    i['state']=state
    i['timeline'].append([time.time(),state])

class Lab:
    def __init__(self,path='lab.db',seed=31,cluster=None):
        self.cluster=cluster
        self.floor=HTTP_FLOOR_MS if cluster else 25
        self.lock=RLock()
        self.db=sqlite3.connect(path,check_same_thread=False)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS spans(id INTEGER PRIMARY KEY, data TEXT);
        CREATE TABLE IF NOT EXISTS incidents(id TEXT PRIMARY KEY, data TEXT);
        CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY, stock INTEGER);
        INSERT OR IGNORE INTO products VALUES(1,42);
        """)
        self.rng=random.Random(seed)
        self.faults={}
        self.last={}
        self.paused=False
        self.monitors={n:Monitor(self.floor) for n in GRAPH}
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, data TEXT);
        CREATE TABLE IF NOT EXISTS alerts(id INTEGER PRIMARY KEY, data TEXT);
        CREATE TABLE IF NOT EXISTS registry(name TEXT PRIMARY KEY, registered REAL);
        """)
        self.db.executemany("INSERT OR IGNORE INTO registry VALUES(?,?)",[(n,time.time()) for n in GRAPH])
        self.db.commit()
        self.recent_paths={}
        self.seq=0
        self.cache=self.read('spans',300)[::-1]
        for i in self.read('incidents',100):
            if i['state'] not in ('Resolved','Escalated'):
                transition(i,'Escalated')
                self.save(i)

    def record(self,table,event,**details):
        if table not in ("audit","alerts"):
            raise ValueError()
        with self.db:
            entry=dict(at=time.time(),event=event,**details)
            self.db.execute(f"insert into {table}(data) values(?)",(json.dumps(entry),))
            self.db.execute(f"delete from {table} where id<=(select max(id)-1000 from {table})")

    def read(self,table,count=50):
        if table not in ('spans','incidents','audit','alerts'):
            raise ValueError()
        return [json.loads(x[0]) for x in self.db.execute(
            f'select data from {table} order by rowid desc limit ?', (count,))]

    def save(self,i):
        self.db.execute('insert or replace into incidents values (?,?)',(i['id'],json.dumps(i)))
        self.db.execute("delete from incidents where rowid in (select rowid from incidents order by rowid desc limit -1 offset 1000) and json_extract(data,'$.state') in ('Resolved','Escalated')")
        self.db.commit()

    def inject(self,service:str,fault:str,level:int=2,duration:int=60):
        if service not in GRAPH or fault not in FAULTS or type(level)!=int or not 1<=level<=3 or type(duration)!=int or not 1<=duration<=120:
            raise ValueError('Invalid scenario')
        if service in self.faults:
            raise ValueError('Already active')
        self.record("audit","injected",service=service,scenario=fault,duration=duration,level=level)
        self.faults[service]=(fault,level,time.monotonic()+duration,uuid.uuid4().hex)

    def request(self,route='orders',root='gateway'):
        if route not in GRAPH['gateway'] or root not in GRAPH:
            raise ValueError()
        if self.cluster is not None:
            return self.cluster.request(route,root,self.faults,self.rng)
        rows=[]
        trace=uuid.uuid4().hex
        def call(n,parent):
            start=time.perf_counter()
            span=uuid.uuid4().hex[:16]
            children=[route] if n=='gateway' else GRAPH[n]
            child=[call(x,span) for x in children]
            code=502 if any(x['code']!=200 for x in child) else 200

            if n=='storage':
                self.db.execute('select stock from products where id=1').fetchone()
            f=self.faults.get(n)
            if f and (f[0] not in ('errors','intermittent') or self.rng.random()<f[1]/4):
                kind,level=f[:2]
                code=FAULTS[kind]
                if kind in ('latency','cpu','timeout'):
                    time.sleep(.035*level)
            elapsed=round((time.perf_counter()-start)*1000,3)
            event=observed_event(code,elapsed,child,self.floor)
            row=dict(service=n,code=code,event=event,trace=trace,span=span,parent=parent,
                     ms=elapsed,end=time.time())
            rows.append(row)
            return row
        call(root,None)
        return rows

    def diagnosis(self):
        from diagnosis import diagnose
        with self.lock:
            now=time.monotonic()
            paths={route:rows for route,(observed,rows) in self.recent_paths.items()
                   if now-observed<=20}
            return diagnose(paths,self.floor)

    def tick(self,route=None):
        with self.lock:
            self.faults={n:f for n,f in self.faults.items() if f[2]>time.monotonic()}
            self.seq+=1
            route=route or ('orders' if self.seq%3 else 'users')
            rows=self.request(route)
            self.recent_paths[route]=(time.monotonic(),rows)
            bad=detect(rows,self.cache,self.floor)
            for row in rows:
                name=row["service"]
                monitor=self.monitors[name]
                previous=monitor.latest.get("alert",False)
                observation=monitor.update(row["ms"],row["code"])
                if previous!=observation["alert"] or observation["missing"]:
                    event="missing" if observation["missing"] else ("alert" if observation["alert"] else "cleared")
                    self.record("alerts",event,service=name,trace=row["trace"],ms=row["ms"],code=row["code"])
            self.cache=(self.cache+rows)[-300:]
            self.db.executemany('insert into spans(data) values(?)',[(json.dumps(r),) for r in rows])
            if self.seq%100==0:
                self.db.execute('delete from spans where id <= (select max(id)-5000 from spans)')
            self.db.commit()
            incidents=self.read('incidents',100)
            for i in incidents:
                if i['state']==FLOW[6] and self.faults.get(i['target'],[None])[-1]!=i['generation']:
                    transition(i,'Escalated')
                    self.save(i)
            if bad:
                prior={x['target']:1 for x in incidents if x['state']=='Resolved'}
                ranking=rank(bad,prior)
                snapshot=self.diagnosis()
                for candidate in ranking:
                    n=candidate['service']
                    if bad[n]['event']=='dependency' or any(x['target']==n and x['state']==FLOW[6] for x in incidents):
                        continue
                    if (n not in self.faults or bad[n]['code']==0) and any(x['target']==n and time.time()-x['timeline'][-1][0]<30 for x in incidents):
                        continue
                    i=dict(id=uuid.uuid4().hex,target=n,state=FLOW[0],timeline=[],ranking=ranking,
                           diagnosis=snapshot,
                           generation=self.faults.get(n,[None])[-1],observations=bad,
                           severity='high' if bad[n]['code']!=200 else 'warning')
                    actionable=i['generation'] and n in snapshot['roots'] and bad[n]['code']!=0
                    for state in FLOW[1:7] if actionable else FLOW[1:5]:
                        transition(i,state)
                    if not actionable:
                        transition(i,'Escalated')
                    self.save(i)
            return rows

    def recover(self,id:str,approve:bool=False):
        with self.lock:
            i=next((x for x in self.read('incidents',100) if x['id']==id),None)
            if not i or i['state']!=FLOW[6]:
                raise ValueError('Inactive incident')
            n=i['target']
            f=self.faults.get(n)
            if not f or f[-1]!=i['generation'] or f[2]<=time.monotonic() or time.monotonic()-self.last.get(n,-100)<5:
                raise ValueError('Expired or cooling down')
            if approve is not True:
                self.record("audit","preview",incident=id,service=n)
                return dict(action='Disable demo fault',target=n,dryRun=True,paused=self.paused,
                            impact="Remove only this injection and verify the affected routes")
            if self.paused:
                raise ValueError("Recovery paused")
            self.record("audit","approved",incident=id,service=n)
            deadline=time.monotonic()+10
            i['before']=self.request(root=n)
            if time.monotonic()>=min(deadline,f[2]) or any(r["event"]=="transport" for r in i["before"]) or i["before"][-1]["event"]!="local":
                transition(i,"Escalated")
                self.save(i)
                self.record("audit","precheck failed",incident=id,service=n)
                return i
            transition(i,FLOW[7])
            self.save(i)
            self.last[n]=time.monotonic()
            if self.last[n]>=min(deadline,f[2]):
                transition(i,'Escalated')
                self.save(i)
                self.record("audit","deadline expired",incident=id,service=n)
                return i
            del self.faults[n]
            self.recent_paths.clear()
            transition(i,FLOW[8])
            from subprocess import SubprocessError
            from recovery_probe import probe_plan
            i['verification'] = 'worker-http-subprocess' if self.cluster else 'in-process-simulation'
            try:
                if self.cluster:
                    i['after'] = self.cluster.verify_recovery(
                        n, self.faults, self.rng, max(0, deadline-time.monotonic()))
                else:
                    i['after'] = [span for root, route in probe_plan(n)
                                  for span in self.request(route, root)]
                failed = (not i['after'] or any(span["code"] != 200 for span in i['after'])
                          or bool(detect(i['after'], [], self.floor))
                          or time.monotonic() >= deadline)
            except (SubprocessError, ValueError, OSError):
                i['after'] = []
                i['verification_error'] = 'Independent probe failed or timed out'
                failed = True
            transition(i,'Escalated' if failed else 'Resolved')
            self.record("audit",i["state"],incident=id,service=n)
            self.save(i)
            return i
