"""Validate one complete child-first trace before accepting it."""
import math
import json
import re
from engine import GRAPH, detect, rank

def validate_trace(rows, trace, root, parent=None):
    if not isinstance(rows,list) or not 1<=len(rows)<=len(GRAPH):
        raise ValueError("Invalid trace size")
    if not isinstance(trace,str) or not re.fullmatch("[0-9a-f]{32}",trace):
        raise ValueError("Invalid trace identifier")
    seen = set()
    expected = root
    for row in reversed(rows):
        if not isinstance(row,dict) or row.get("trace")!=trace or row.get("parent")!=parent:
            raise ValueError("Broken span chain")
        service, span = row.get("service"), row.get("span")
        if service!=expected or service not in GRAPH or not isinstance(span,str) or not re.fullmatch("[0-9a-f]{16}",span) or span in seen:
            raise ValueError("Invalid span")
        if type(row.get("code"))!=int or row["code"] not in (0,200,409,500,502,503,504,507):
            raise ValueError("Invalid status")
        if "event" not in row or row["event"] not in ("ok","local","dependency","transport",None):
            raise ValueError("Invalid event")
        for field in ("ms","end","cpu_ms","db_ms","rss_bytes"):
            if field in ("cpu_ms","db_ms","rss_bytes") and row.get(field) is None:
                continue
            n=row.get(field)
            if type(n) not in (float,int) or not 0<=n<=1e12 or not math.isfinite(n):
                raise ValueError("Invalid measurement")
        seen.add(span)
        parent=span
        if len(seen)<len(rows):
            child=rows[-len(seen)-1]
            if not isinstance(child,dict) or child.get("service") not in GRAPH[service]:
                raise ValueError("Invalid dependency")
            expected=child["service"]
    return rows


def normalize(rows):
    # Order an untrusted batch by parent links, never by arrival time.
    if not isinstance(rows,list) or not 1 <= len(rows) <= len(GRAPH):
        raise ValueError('Invalid batch')
    fields={'service','trace','span','parent','end','ms','event','code','pid','sdk','rss_bytes','db_ms','cpu_ms'}
    by_parent={}
    for row in rows:
        if not isinstance(row,dict) or set(row)-fields or 'parent' not in row:
            raise ValueError('Unknown field')
        if 'sdk' in row and type(row['sdk']) is not bool:
            raise ValueError('Invalid SDK flag')
        if 'pid' in row and (type(row['pid'])!=int or not 0<row['pid']<2**32):
            raise ValueError('Invalid process')
        parent = row['parent']
        span = row.get('span')
        if (parent is not None and not isinstance(parent, str)) or not isinstance(span, str):
            raise ValueError('Invalid span reference')
        if parent in by_parent:
            raise ValueError('Duplicate or branched span')
        by_parent[row['parent']]=row
    ordered=[]
    parent=None
    while parent in by_parent:
        row=by_parent.pop(parent)
        ordered.append(row)
        parent=row.get('span')
    if by_parent or not ordered:
        raise ValueError('Disconnected spans')
    root=ordered[0]
    return validate_trace(ordered[::-1],root.get('trace'),root.get('service'))


def ingest(lab, rows):
    rows=normalize(rows)
    key=rows[0]['trace']
    data=json.dumps(rows,sort_keys=True)
    with lab.db:
        lab.db.execute('CREATE TABLE IF NOT EXISTS imports(trace TEXT PRIMARY KEY,data TEXT)')
        old=lab.db.execute('SELECT data FROM imports WHERE trace=?',(key,)).fetchone()
        if old and old[0]!=data:
            raise ValueError('Conflicting trace')
        if not old:
            lab.db.execute('INSERT INTO imports VALUES (?,?)',(key,data))
            lab.db.execute('DELETE FROM imports WHERE rowid IN (SELECT rowid FROM imports ORDER BY rowid DESC LIMIT -1 OFFSET 500)')
    return dict(trace=key,duplicate=bool(old),ranking=rank(detect(rows,[],lab.floor)),readOnly=True)


def metrics(rows):
    summary={}
    for name in GRAPH:
        group=[r for r in rows if r['service']==name]
        if group:
            durations = sorted(row['ms'] for row in group)
            percentiles = {
                f'p{p}_ms': durations[math.ceil(p * len(durations) / 100) - 1]
                if len(durations) >= minimum else None
                for p, minimum in ((50, 2), (95, 20), (99, 100))
            }
            summary[name]=dict(requests=len(group),errors=sum(r['code']!=200 for r in group),
                               mean_ms=sum(r['ms'] for r in group)/len(group),
                               dependency_errors=sum(r['event']=='dependency' and r['code']!=200 for r in group),
                               cpu_ms=sum(r['cpu_ms'] for r in group)
                               if all(r.get('cpu_ms') is not None for r in group) else None,
                               **percentiles)
    return summary
