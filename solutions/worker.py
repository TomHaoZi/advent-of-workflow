import os,sys,time,importlib
from pathlib import Path
from dapr.ext.workflow import WorkflowRuntime

n=int(sys.argv[1])
app_id=os.environ['APP_ID']
module='app' if app_id=='station' else 'remote'
app=importlib.import_module(f'challenge-{n}.{module}')
rt=WorkflowRuntime()
for fn in getattr(app,'workflows',[]): rt.register_workflow(fn)
for fn in app.activities: rt.register_activity(fn)
rt.start()
try:
    assert rt.wait_for_worker_ready()
    print('Ready',app_id,flush=True)
    while not Path('.local/stop').exists(): time.sleep(.3)
finally: rt.shutdown()
