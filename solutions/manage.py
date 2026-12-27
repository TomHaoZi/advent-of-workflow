import sys,json,uuid
from pathlib import Path
from datetime import datetime,timezone
from dapr.ext.workflow import DaprWorkflowClient

n,command=sys.argv[1:]
root=Path('challenge-'+n)
client=DaprWorkflowClient()
state=Path('.local/current'+n)
if command=='start':
    name={'11':'shipment','12':'christmas_eve'}[n]
    iid=client.schedule_new_workflow(name,input=json.loads((root/'input.json').read_text()),
                                     instance_id='pole'+n+'-'+uuid.uuid4().hex[:9])
    state.write_text(iid)
else:
    iid=state.read_text()
    if command=='confirm' and n=='11':
        client.raise_workflow_event(iid,'shipment-confirmed',data={'carrier':'polar-express'})
    elif command=='go' and n=='12':
        client.raise_workflow_event(iid,'go-no-go',data={'decision':'go'})
    elif command=='pause': client.pause_workflow(iid)
    elif command=='resume': client.resume_workflow(iid)
    elif command!='status': raise ValueError('Unknown operation')
obj=client.get_workflow_state(iid).to_json()
line=[datetime.now(timezone.utc).isoformat(),iid,command,obj['runtime_status'],obj['serialized_custom_status']]
print(*line)
with (root/'management.log').open('a') as f: print(*line,file=f)
if obj['runtime_status']=='COMPLETED':
    obj['output']=json.loads(obj.pop('serialized_output'))
    (root/'run.json').write_text(json.dumps(obj,default=str,indent=2)+'\n')
    print(obj['output'])
if obj['runtime_status']=='FAILED': raise RuntimeError(obj)
