from datetime import timedelta

def read_telemetry(ctx,data):
    rows=[(62,310,False),(91,320,False),(70,455,False),(66,300,True)]
    if data['reindeer']!='Comet' or not 1<=data['cycle']<=len(rows):
        raise ValueError('Missing reading')
    heart,tension,ready=rows[data['cycle']-1]
    return dict(heartRate=heart,harnessTension=tension,flightReady=ready)

def monitor(ctx,data):
    cycle=data['cycle']
    row=yield ctx.call_activity(read_telemetry,input=data)
    alerts=data['alerts']+[dict(cycle=cycle,metric=k,value=row[k])
                           for k,limit in [('heartRate',85),('harnessTension',400)] if row[k]>limit]
    if row['flightReady'] or cycle>=data['cycleBudget']:
        return dict(cyclesRun=cycle,alerts=alerts,alertCount=len(alerts),
                    status='flight-ready' if row['flightReady'] else 'budget-exhausted')
    yield ctx.create_timer(timedelta(seconds=2))
    ctx.continue_as_new(dict(data,cycle=cycle+1,alerts=alerts))

activities=[read_telemetry]
workflows=[monitor]
