from dapr.ext.workflow import when_all

def load_roster(ctx,row):
    if row['households']<0: raise ValueError('Negative household count')
    return row['households']

def allocate_capacity(ctx,n):
    return (n+49)//50

def seal_manifest(ctx,row):
    return 'MAN-'+row['district']

def district_plan(ctx,data):
    count=yield ctx.call_activity(load_roster,input=data)
    loads=yield ctx.call_activity(allocate_capacity,input=count)
    row=dict(district=data['district'],households=count,sleighLoads=loads)
    manifest=yield ctx.call_activity(seal_manifest,input=row)
    return dict(row,manifestId=manifest)

def relay(ctx,data):
    jobs=[ctx.call_child_workflow(district_plan,input=d) for d in data['districts']]
    rows=(yield when_all(jobs)) if jobs else []
    return dict(planId=data['planId'],districts=rows,totalHouseholds=sum(d['households'] for d in rows),
                totalSleighLoads=sum(d['sleighLoads'] for d in rows))

activities=[load_roster,allocate_capacity,seal_manifest]
workflows=[relay,district_plan]
