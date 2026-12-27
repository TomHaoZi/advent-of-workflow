from dapr.ext.workflow import TaskFailedError,when_all
from support import attempt,retry

class SupplierClosed(Exception):
    pass

def test_tube(ctx,tube):
    n=attempt(tube['instance'],tube['tubeId'])
    if n<=tube['failFirst']: raise RuntimeError('Flicker')
    return dict(tubeId=tube['tubeId'],attempts=n)

def order_replacement(ctx,order):
    if order['supplier']=='closed': raise SupplierClosed('supplier closed')
    return dict(status='ordered',tubes=order['worn'])

def inspect_bank(ctx,data):
    tasks=[ctx.call_activity(test_tube,input=dict(t,instance=ctx.instance_id),retry_policy=retry())
           for t in data['tubes']]
    rows=yield when_all(tasks)
    worn=[row['tubeId'] for row in rows if row['attempts']>1]
    try:
        order=yield ctx.call_activity(order_replacement,input=dict(worn=worn,supplier=data['supplier']))
    except TaskFailedError as e:
        order=dict(status='failed',reason=e.details.message)
    return dict(tubes=rows,worn=worn,wornCount=len(worn),totalAttempts=sum(t['attempts'] for t in rows),
                replacement=order)

activities=[test_tube,order_replacement]
workflows=[inspect_bank]
