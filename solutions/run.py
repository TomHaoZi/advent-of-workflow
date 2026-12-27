import importlib, json, sys, uuid
from pathlib import Path
from dapr.ext.workflow import WorkflowRuntime, DaprWorkflowClient, WorkflowStatus

def execute(n,label="run"):
    root = Path(f'challenge-{n:02}')
    app = importlib.import_module(root.name+'.app')
    rt = WorkflowRuntime()
    for fn in app.workflows: rt.register_workflow(fn)
    for fn in app.activities: rt.register_activity(fn)
    rt.start()
    try:
        if not rt.wait_for_worker_ready(): raise TimeoutError('worker unavailable')
        c = DaprWorkflowClient()
        data = json.loads((root/'input.json').read_text())
        iid = c.schedule_new_workflow(app.workflows[0],input=data,instance_id=f'pole{n:02}-'+uuid.uuid4().hex[:9])
        if label == 'operator':
            c.wait_for_workflow_start(iid,timeout_in_seconds=10)
            c.raise_workflow_event(iid,'verdict',data={'verdict':'naughty'})
        result = c.wait_for_workflow_completion(iid,timeout_in_seconds=120)
        print(result)
        if result.runtime_status != WorkflowStatus.COMPLETED: raise RuntimeError(result)
        record = result.to_json()
        for key in ['input','output']: record[key]=json.loads(record.pop('serialized_'+key))
        (root/(label+'.json')).write_text(json.dumps(record,default=str,indent=2)+'\n')
    finally:
        rt.shutdown()

if __name__=='__main__': execute(int(sys.argv[1]),*sys.argv[2:])
