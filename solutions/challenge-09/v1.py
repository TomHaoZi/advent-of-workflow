def plan_region(ctx,region):
    return dict(region=region,legs=dict(north=4,east=3,south=5,west=2)[region])

def route_v1(ctx,data):
    yield ctx.wait_for_external_event('dispatch')
    routes=[]
    for name in data['regions']:
        routes.append((yield ctx.call_activity(plan_region,input=name)))
    return dict(version='v1',routes=routes,totalLegs=sum(r['legs'] for r in routes))
