from http.server import BaseHTTPRequestHandler,HTTPServer
from uuid import uuid4
import json
from dapr.ext.workflow import WorkflowRuntime,DaprWorkflowClient
from app import stage,mission

def new_id():
    return 'pole08-'+uuid4().hex[:9]

class Control(BaseHTTPRequestHandler):
    def reply(self,obj,code=200):
        data=json.dumps(obj,default=str).encode()
        self.send_response(code)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def accepted(self,iid):
        owned.add(iid)
        self.reply(dict(instance_id=iid,statusUrl='/'+iid),202)

    def do_GET(self):
        iid=self.path.strip('/')
        if iid not in owned: return self.send_error(404)
        state=client.get_workflow_state(iid)
        if not state: return self.send_error(404)
        obj=state.to_json()
        obj['events']=[(e.event_id,e.event_type.name,e.name) for e in client.get_workflow_history(iid)]
        self.reply(obj)

    def do_POST(self):
        if self.headers.get('Content-Type')!='application/json': return self.send_error(415)
        try:
            size=int(self.headers['Content-Length'])
            if not 0<size<=8192: return self.send_error(400)
            data=json.loads(self.rfile.read(size))
            if self.path=='/start':
                if not data['stages'] or not 1<=data['holdSeconds']<=600: raise ValueError('Invalid stages or delay')
                return self.accepted(client.schedule_new_workflow(mission,input=data,instance_id=new_id()))
            iid,op=self.path.strip('/').split('/')
            if iid not in owned: return self.send_error(404)
            if op=='rerun':
                return self.accepted(client.rerun_workflow_from_event(iid,int(data['eventId']),new_instance_id=new_id()))
            if op=='go-no-go':
                if data['decision'] not in ('go','no-go'): raise ValueError('Invalid decision')
                client.raise_workflow_event(iid,op,data=data)
            else:
                {'pause':client.pause_workflow,'resume':client.resume_workflow,
                 'terminate':client.terminate_workflow,'purge':client.purge_workflow}[op](iid)
            self.reply(dict(accepted=op))
        except Exception as error:
            self.reply(dict(error=str(error)),400)

if __name__=='__main__':
    owned=set()
    rt=WorkflowRuntime()
    rt.register_workflow(mission)
    rt.register_workflow(stage)
    rt.start()
    try:
        assert rt.wait_for_worker_ready()
        client=DaprWorkflowClient()
        server=HTTPServer(('127.0.0.1',36440),Control)
        server.timeout=1
        from pathlib import Path
        for _ in range(900):
            if Path('.local/stop-api').exists(): break
            server.handle_request()
        server.server_close()
        Path('.local/stop-api').unlink(missing_ok=True)
    finally: rt.shutdown()
