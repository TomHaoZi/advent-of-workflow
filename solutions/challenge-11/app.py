from datetime import timedelta
from dapr.ext.workflow import when_any,when_all
from support import retry

def shipment(ctx,data):
    target='southern-workshop'
    tasks=[ctx.call_activity('paint',app_id=target,retry_policy=retry(),
            input=dict(instance=ctx.instance_id,toy=t,colour=data['colour'])) for t in data['toys']]
    painted=yield when_all(tasks)
    ctx.set_custom_status('awaiting shipment')
    event=ctx.wait_for_external_event('shipment-confirmed')
    timer=ctx.create_timer(timedelta(seconds=60))
    winner=yield when_any([event,timer])
    carrier=event.get_result()['carrier'] if winner==event else 'unconfirmed'
    check=yield ctx.call_activity('quality_check',app_id=target,input=dict(toys=painted,colour=data['colour']))
    ctx.set_custom_status('checked')
    return dict(shipmentId=data['shipmentId'],toys=painted,carrier=carrier,
                paintAttempts=sum(t['attempts'] for t in painted),**check)

workflows=[shipment]
activities=[]
