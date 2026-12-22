"""Windows Edge demo capture with isolated in-memory data."""
from app import HTTPServer, Handler, Lab, BASE
import tempfile, subprocess, threading
from services import Cluster
if __name__=="__main__":
 with Cluster() as cluster, HTTPServer(('127.0.0.1',0), Handler) as s, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
    s.lab=Lab(':memory:',cluster=cluster)
    for _ in range(30):
        s.lab.tick()
    s.lab.inject('inventory','latency')
    s.lab.inject('users','unavailable')
    s.lab.tick('users')
    for _ in range(5):
        s.lab.tick('orders')
    threading.Thread(target=s.serve_forever,daemon=True).start()
    subprocess.run([r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe','--headless','--disable-gpu','--no-first-run','--disable-background-networking','--user-data-dir='+profile,'--virtual-time-budget=3500','--screenshot='+str(BASE/'docs/dashboard-multiple.png'),'--window-size=1440,1790',f'http://127.0.0.1:{s.server_port}'],creationflags=subprocess.CREATE_NO_WINDOW,timeout=30,check=True)
    s.shutdown()
