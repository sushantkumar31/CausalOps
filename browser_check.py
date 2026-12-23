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
const initialTheme=document.documentElement.dataset.theme
$('theme').click()
check(document.documentElement.dataset.theme!==initialTheme,'theme switch')
check(localStorage.getItem('causalops.theme')===document.documentElement.dataset.theme,'theme preference')
$('theme').click()
document.dispatchEvent(new KeyboardEvent('keydown',{key:'k',ctrlKey:true}))
check($('commands').open,'command palette')
$('commands').close()
check(d.mode==='http','mode')
check(window===top||innerWidth===Number(window.frameElement.dataset.width),'width')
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
tab(1)
$('stage').value=''
render()
const assistant=$('assistant').querySelector('form')
assistant.elements.question.value='verification'
await askIncident(assistant)
check(assistant.querySelector('pre').textContent.includes('/incidents/'),'assistant citation')

tab(3)
check(main.textContent.includes('Signal changes'),'signals')
check($('pageTitle').textContent==='Signals','context title')
check($('signalChart').textContent.includes('measured spans'),'measured chart')
inspectChart()
check($('chartDialog').open,'chart inspection')
$('chartDialog').close()
check(document.querySelector('nav button[aria-current=page]').textContent==='Signals','navigation state')
check(main.querySelector('table').querySelectorAll('th').length===main.querySelector('tbody tr').cells.length,'signal columns')
tab(2)
check(main.textContent.includes('sustained')&&main.textContent.includes('Top two baseline'),'experiments')
check(main.textContent.includes('Matched HTTP'),'paired')
check(main.textContent.includes('CPU autoencoder'),'model comparison')
showExperiment('models')
check(main.textContent.includes('CPU autoencoder')&&!main.textContent.includes('Two simultaneous faults'),'experiment selection')
showExperiment('all')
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
            width, height = self.server.viewport
            page = (f'<style>body{{margin:0;background:#151613}}</style>'
                    f'<iframe src="/" data-width="{width}" width="{width}" height="{height}" '
                    'style="border:0"></iframe>').encode()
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
            script = SCRIPT
            capture = next((arg.split("=", 1)[1] for arg in sys.argv if arg.startswith("--capture=")), None)
            if capture in {"0", "1", "2", "3", "4"}:
                script = script.replace(b"if(innerWidth<700)tab(0)", ("tab("+capture+")").encode())
            if "--light-capture" in sys.argv:
                script = script.replace(b"document.title='BROWSER_PASS'", b"applyTheme(true);document.title='BROWSER_PASS'")
            data=data.replace(b'setInterval(refresh,2000)',b'').replace(b'</html>',script+b'</html>')
        return super().reply(data,status,mime)

    def send_header(self,key,value):
        if getattr(self.server,"mobile",False) and self.path=='/' and key in ('X-Frame-Options','Content-Security-Policy'):
            return
        super().send_header(key,value)


if __name__=="__main__":
    dimensions = next((arg.split("=",1)[1] for arg in sys.argv if arg.startswith("--viewport=")), None)
    mobile = "--mobile" in sys.argv or dimensions is not None
    viewport = tuple(map(int, dimensions.split("x"))) if dimensions else (390, 1500)
    screenshot = next((arg.split("=",1)[1] for arg in sys.argv if arg.startswith("--screenshot=")), None)

    with Cluster() as cluster, HTTPServer(('127.0.0.1',0),SmokeHandler) as server, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        server.mobile=mobile
        server.viewport=viewport
        server.lab=Lab(':memory:',cluster=cluster)
        # Seed observed spans without pre-generating an incident for the empty-state fixture.
        server.lab.cache.extend(server.lab.request())
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            result=subprocess.run([r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe','--headless','--disable-gpu','--no-first-run','--disable-background-networking','--user-data-dir='+profile,'--virtual-time-budget=3500','--screenshot='+str(screenshot or BASE/'docs'/('mobile.png' if mobile else 'experiments.png')),(f'--window-size={viewport[0]+24},{viewport[1]+24}' if mobile else '--window-size=1440,1950'),f'http://127.0.0.1:{server.server_port}'+('/mobile-frame' if mobile else '')],creationflags=subprocess.CREATE_NO_WINDOW,timeout=25,check=True)
            title=getattr(server,'outcome','no callback')
            print(title)
            if title!='BROWSER_PASS':
                raise RuntimeError('Edge flow did not finish')
            (BASE/'docs'/('mobile-test.txt' if mobile else 'browser-test.txt')).write_text('Edge headless / isolated HTTP workers / PASS\nInjection, incident search, trace detail, pause, resume, preview, approval, verification, audit, signals, experiment rendering.\n')
        finally:
            server.shutdown()
            server.lab.db.close()
