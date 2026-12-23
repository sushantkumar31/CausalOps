"""Headless Edge smoke test, exclusively against a temporary lab."""
import subprocess, sys
import tempfile
import threading
from app import BASE, Handler, HTTPServer, Lab
from services import Cluster

SCRIPT = b"""<script>
(async()=>{
function check(ok,what){if(!ok)throw Error(what)}
await refresh()
check(d.mode==='http','mode')
check(window===top||innerWidth===390,'width')
check(document.documentElement.scrollWidth<=innerWidth,'viewport')
check(main.textContent.includes('No matching incidents'),'empty')
const realFetch=window.fetch
window.fetch=async()=>new Response('{}',{status:503})
await refresh()
check(main.textContent.includes('Telemetry unavailable')&&$('controls').inert,'offline')
window.fetch=realFetch
await refresh()
document.querySelector('g[role=button]').dispatchEvent(new KeyboardEvent('keydown',{keyCode:13}))
pick('inventory')
$('level').value='1'
$('fault').value='config'
await inject()
await fetch('/shop/orders')
await refresh()
const item=d.incidents.find(x=>x.target==='inventory')
check(item,'incident')
document.querySelectorAll('nav button')[1].click()
$('stage').value='Resolved'
render()
check(main.textContent.includes('No matching incidents'),'filter')
$('stage').value='Awaiting approval'
$('query').value='inventory'
render()
check(main.textContent.includes('Timeline'),'history')
await inspectTrace(item.observations.inventory.trace)
check($('traceRows').textContent.includes('storage'),'trace')
$('traceView').close()
tab(4)
await togglePause()
check(d.paused,'pause')
await togglePause()
await review(item.id)
check($('modal').open,'preview')
$('modal').querySelector('button').click()
check(!$('modal').open,'cancel')
await review(item.id)
let result=await approve()
check(result.state==='Resolved','verification')
check(main.textContent.includes('passed'),'audit')
tab(3)
check(main.textContent.includes('Signal changes'),'signals')
check($('pageTitle').textContent==='Signals','context title')
check(document.querySelector('nav button[aria-current=page]').textContent==='Signals','navigation state')
check(main.querySelector('table').querySelectorAll('th').length===main.querySelector('tbody tr').cells.length,'signal columns')
tab(2)
check(main.textContent.includes('sustained')&&main.textContent.includes('Top two baseline'),'experiments')
check(main.textContent.includes('Matched HTTP'),'paired')
check(main.textContent.includes('CPU autoencoder'),'model comparison')
check(main.querySelector('th[scope=col]'),'table semantics')
let downloaded=false
const click=HTMLAnchorElement.prototype.click
HTMLAnchorElement.prototype.click=function(){downloaded=this.download.endsWith('.json')&&this.href.startsWith('blob:')}
exportResults()
HTMLAnchorElement.prototype.click=click
check(downloaded,'export')
const preview=await (await realFetch('/recorded')).text()
check(preview.includes('READ ONLY')&&!preview.includes('/recover'),'static')
check(document.documentElement.scrollWidth<=innerWidth,'results viewport')
if(innerWidth<700)tab(0)
document.title='BROWSER_PASS'
})().catch(e=>document.title='FAIL '+e.message).finally(()=>fetch('/smoke/'+encodeURIComponent(document.title)))
</script>"""


class SmokeHandler(Handler):
    def do_GET(self):
        if self.path=='/mobile-frame':
            page=b'<style>body{margin:0;background:#0a1019}</style><iframe src="/" width="390" height="1500" style="border:0"></iframe>'
            self.send_response(200)
            self.send_header('Content-Type','text/html')
            self.end_headers()
            self.wfile.write(page)
            return
        if self.path.startswith('/smoke/'):
            self.server.outcome=self.path[7:]
            return self.reply({})
        super().do_GET()

    def log_message(self,*args):
        print(self.path,flush=True)

    def reply(self,data,status=200,mime=None):
        if self.path=='/' and isinstance(data,bytes):
            data=data.replace(b'setInterval(refresh,2000)',b'').replace(b'</html>',SCRIPT+b'</html>')
        return super().reply(data,status,mime)

    def send_header(self,key,value):
        if getattr(self.server,"mobile",False) and self.path=='/' and key in ('X-Frame-Options','Content-Security-Policy'):
            return
        super().send_header(key,value)


if __name__=="__main__":
    mobile='--mobile' in sys.argv
    with Cluster() as cluster, HTTPServer(('127.0.0.1',0),SmokeHandler) as server, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        server.mobile=mobile
        server.lab=Lab(':memory:',cluster=cluster)
        server.lab.tick()
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            result=subprocess.run([r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe','--headless','--disable-gpu','--no-first-run','--disable-background-networking','--user-data-dir='+profile,'--virtual-time-budget=3500','--screenshot='+str(BASE/'docs'/('mobile.png' if mobile else 'experiments.png')),('--window-size=390,1500' if mobile else '--window-size=1440,1950'),f'http://127.0.0.1:{server.server_port}'+('/mobile-frame' if mobile else '')],creationflags=subprocess.CREATE_NO_WINDOW,timeout=25,check=True)
            title=getattr(server,'outcome','no callback')
            print(title)
            if title!='BROWSER_PASS':
                raise RuntimeError('Edge flow did not finish')
            (BASE/'docs'/('mobile-test.txt' if mobile else 'browser-test.txt')).write_text('Edge headless / isolated HTTP workers / PASS\nInjection, incident search, trace detail, pause, resume, preview, approval, verification, audit, signals, experiment rendering.\n')
        finally:
            server.shutdown()
            server.lab.db.close()
