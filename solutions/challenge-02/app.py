from dapr.ext.workflow import when_all

WEIGHTS = dict(TRAIN=1200,DOLL=450,KITE=300,ROBOT=2100,DRUM=950,BLOCKS=600,PUZZLE=350,YOYO=80)

def manufacture(ctx,toy):
    return dict(toy=toy,grams=WEIGHTS.get(toy,0),defective=toy=='YOYO' or toy not in WEIGHTS)

def crate_manifest(ctx,data):
    tasks = [ctx.call_activity(manufacture,input=t) for t in data['toys']]
    rows = (yield when_all(tasks)) if tasks else []
    rejects = [r['toy'] for r in rows if r['defective']]
    return dict(crateId=data['crateId'],count=len(rows),built=len(rows)-len(rejects),
                defective=rejects,totalWeightGrams=sum(r['grams'] for r in rows if not r['defective']))

activities=[manufacture]
workflows=[crate_manifest]
