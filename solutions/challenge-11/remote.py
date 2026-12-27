import os
from support import attempt

def paint(ctx,data):
    n=attempt(data['instance'],data['toy'])
    if data['toy']=='KITE' and n==1: raise RuntimeError('Wet base coat')
    return dict(toy=data['toy'],colour=data['colour'],paintedBy=os.environ['APP_ID'],attempts=n)

def quality_check(ctx,data):
    passed=bool(data['toys']) and all(t['colour']==data['colour'] for t in data['toys'])
    return dict(passed=passed,checkedBy=os.environ['APP_ID'])

activities=[paint,quality_check]
