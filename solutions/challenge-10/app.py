from dapr.ext.workflow import when_all
from support import attempt,retry

def assemble(ctx,data):
    toy=data['toy']
    count=attempt(data['child'],toy)
    if toy=='ROBOT' and count==1: raise RuntimeError('Needs recalibration')
    weights=dict(TRAIN=1200,DOLL=450,KITE=300,ROBOT=2100,DRUM=950,BLOCKS=600,PUZZLE=350)
    return dict(toy=toy,weightGrams=weights[toy])

def crate(ctx,data):
    tasks=[ctx.call_activity(assemble,input=dict(child=ctx.instance_id,toy=t),retry_policy=retry())
           for t in data['toys']]
    items=yield when_all(tasks)
    return dict(crateId=data['crateId'],itemCount=len(items),weightGrams=sum(i['weightGrams'] for i in items))

def batch(ctx,data):
    jobs=[ctx.call_child_workflow(crate,input=c) for c in data['crates']]
    rows=yield when_all(jobs)
    return dict(crates=rows,totalItems=sum(c['itemCount'] for c in rows),
                totalWeightGrams=sum(c['weightGrams'] for c in rows))

workflows=[batch,crate]
activities=[assemble]
