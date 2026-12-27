from support import retry,attempt
from v1 import plan_region

def check_airspace(ctx,iid):
    if attempt(iid,'airspace')==1: raise RuntimeError('Pending clearance')
    return 'clear'

def region_child(ctx,name):
    return (yield ctx.call_activity(plan_region,input=name))

def route_v2(ctx,data):
    yield ctx.wait_for_external_event('dispatch')
    routes=[]
    for name in data['regions']:
        routes.append((yield ctx.call_child_workflow(region_child,input=name)))
    clearance=yield ctx.call_activity(check_airspace,input=ctx.instance_id,retry_policy=retry())
    return dict(version='v2',routes=routes,totalLegs=sum(r['legs'] for r in routes),airspace=clearance)
