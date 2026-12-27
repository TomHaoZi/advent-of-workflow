from dapr.ext.workflow import when_all
from support import retry

def calculate_loads(ctx,n):
    if n<0: raise ValueError('Invalid household count')
    return (n+49)//50

def manifest(ctx,row):
    return dict(row,manifestId='MAN-'+row['district'])

def district(ctx,row):
    loads=yield ctx.call_activity(calculate_loads,input=row['households'])
    return (yield ctx.call_activity(manifest,input=dict(row,sleighLoads=loads)))

def christmas_eve(ctx,data):
    children=[ctx.call_child_workflow(district,input=d) for d in data['districts']]
    plans=yield when_all(children)
    loads=sum(p['sleighLoads'] for p in plans)
    fuel=yield ctx.call_activity('fuel_sleigh',input=loads,app_id='hangar',retry_policy=retry())
    ctx.set_custom_status('awaiting decision')
    vote=yield ctx.wait_for_external_event('go-no-go')
    status='launched' if vote['decision']=='go' else 'scrubbed'
    ctx.set_custom_status(status)
    return dict(launchId=data['launchId'],districts=plans,totalSleighLoads=loads,status=status,**fuel)

workflows=[christmas_eve,district]
activities=[calculate_loads,manifest]
