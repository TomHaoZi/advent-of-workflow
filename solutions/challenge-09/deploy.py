from datetime import datetime,timezone
from pathlib import Path
import json,sys,uuid
from dapr.ext.workflow import WorkflowRuntime,DaprWorkflowClient
from v1 import plan_region,route_v1

root=Path('challenge-09')
def note(*args):
    with (root/'deployment.log').open('a') as f:
        print(datetime.now(timezone.utc).isoformat(),*args,file=f)

rt=WorkflowRuntime()
rt.register_workflow(route_v1)
rt.register_activity(plan_region)
latest=route_v1
if sys.argv[1]=='v2':
    from v2 import region_child,route_v2,check_airspace
    rt.register_workflow(route_v2)
    rt.register_workflow(region_child)
    rt.register_activity(check_airspace)
    latest=route_v2

rt.start()
try:
    assert rt.wait_for_worker_ready()
    c=DaprWorkflowClient()
    note('Worker ready',latest.__name__)
    iid=c.schedule_new_workflow(latest,input=json.loads((root/'input.json').read_text()),instance_id='pole09-'+uuid.uuid4().hex[:9])
    note('Started',iid,c.wait_for_workflow_start(iid,timeout_in_seconds=10).runtime_status)
    saved=Path('.local/pending')
    if latest==route_v1:
        saved.write_text(iid)
    else:
        old=saved.read_text()
        note('After restart',old,c.get_workflow_state(old).runtime_status)
        for label,key in [('v1',old),('v2',iid)]:
            c.raise_workflow_event(key,'dispatch',data={})
            note('Sent dispatch',key)
            obj=c.wait_for_workflow_completion(key,timeout_in_seconds=30).to_json()
            obj['output']=json.loads(obj.pop('serialized_output'))
            assert obj['output']['version']==label and obj['output']['totalLegs']==7
            (root/(label+'.json')).write_text(json.dumps(obj,default=str,indent=2)+'\n')
finally:
    rt.shutdown()
    note('Stopped',latest.__name__)
