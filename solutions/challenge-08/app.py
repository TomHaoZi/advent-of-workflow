from datetime import timedelta

def stage(ctx,name):
    if False: yield
    return dict(stage=name,status='complete')

def mission(ctx,data):
    done=[]
    for i,name in enumerate(data['stages']):
        if i:
            ctx.set_custom_status('holding')
            yield ctx.create_timer(timedelta(seconds=data['holdSeconds']))
        done.append((yield ctx.call_child_workflow(stage,input=name)))
    ctx.set_custom_status('awaiting decision')
    vote=yield ctx.wait_for_external_event('go-no-go')
    if vote['decision']=='go':
        done.append((yield ctx.call_child_workflow(stage,input='ignite')))
        status='launched'
    else:
        status='scrubbed'
    ctx.set_custom_status(status)
    return dict(stages=done,status=status,stagesCompleted=len(done))
