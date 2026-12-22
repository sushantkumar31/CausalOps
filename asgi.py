"""FastAPI transport sharing the local lab's route logic and policy."""
from io import BytesIO
from types import SimpleNamespace

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool

from app import Handler, TOKEN
from api_contract import openapi


class Adapter:
    allowed = Handler.allowed
    read_route = Handler.read_route

    def __init__(self, request, lab, body):
        self.server=SimpleNamespace(lab=lab,server_port=request.scope["server"][1])
        self.path=request.url.path + ("?"+request.url.query if request.url.query else "")
        self.rfile=BytesIO(body)
        self.headers={k.title():v for k,v in request.headers.items()}
        self.headers["Content-Length"]=str(len(body))

    def reply(self,data,status=200,mime=None):
        headers={"Cache-Control":"no-store","X-Frame-Options":"DENY",
                 "Content-Security-Policy":"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'"}
        if isinstance(data,bytes):
            return Response(data,status,headers,media_type=mime or "text/html")
        return JSONResponse(data,status,headers)


def create_app(lab):
    api=FastAPI(title="CausalOps",docs_url=None,redoc_url=None,openapi_url=None)
    api.openapi=openapi

    async def dispatch(request:Request):
        if not request.client or request.client.host!="127.0.0.1":
            return JSONResponse({"error":"Local only"},403)
        for key in ("host","origin","x-lab","content-length"):
            if len(request.headers.getlist(key))>1:
                return JSONResponse({"error":"Duplicate header"},400)
        body=bytearray()
        write=request.method=="POST"
        if write:
            if request.headers.get("x-lab")!=TOKEN:
                return JSONResponse({"error":"Forbidden"},403)
            limit=8192 if request.url.path=="/ingest" else 1024
            async for part in request.stream():
                if len(body)+len(part)>limit:
                    return JSONResponse({"error":"Body limit"},413)
                body.extend(part)
        handler=Adapter(request,lab,body)
        return await run_in_threadpool(Handler.do_POST if write else Handler.do_GET,handler)

    api.add_api_route("/",dispatch,methods=["GET"])
    for path,operations in openapi()["paths"].items():
        api.add_api_route(path,dispatch,methods=[op.upper() for op in operations])
    return api


def serve():
    import uvicorn
    from app import runtime
    with runtime() as lab:
        uvicorn.run(create_app(lab),host="127.0.0.1",port=8765,proxy_headers=False,
                    limit_concurrency=16,timeout_keep_alive=3,server_header=False)


if __name__=="__main__":
    serve()
