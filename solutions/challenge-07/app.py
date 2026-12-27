from dapr.ext.workflow import TaskFailedError
from support import retry

def reserve_stock(ctx,b):
    if b['quantity']<=0: raise ValueError('Invalid quantity')
    return dict(booking=b['bookingId'],stock=b['toy'],units=b['quantity'])

def reserve_wrapping_line(ctx,b):
    return dict(booking=b['bookingId'],line=b['wrappingLine'])

def reserve_sleigh_bay(ctx,b):
    return dict(booking=b['bookingId'],bay=b['sleighBay'])

def assign_pilot(ctx,b):
    if not b['pilotAvailable']: raise RuntimeError('Pilot unavailable')
    return dict(booking=b['bookingId'],pilot=b['pilot'])

def release_stock(ctx,ticket):
    return dict(released=ticket['stock'],units=ticket['units'])

def release_wrapping_line(ctx,ticket):
    return dict(released=ticket['line'])

def release_sleigh_bay(ctx,ticket):
    return dict(released=ticket['bay'])

steps=[(reserve_stock,release_stock),(reserve_wrapping_line,release_wrapping_line),
       (reserve_sleigh_bay,release_sleigh_bay),(assign_pilot,None)]

def book(ctx,data):
    completed,undo,compensations=[],[],[]
    for reserve,release in steps:
        try:
            ticket=yield ctx.call_activity(reserve,input=data,retry_policy=retry())
        except TaskFailedError:
            for compensate,receipt in reversed(undo):
                yield ctx.call_activity(compensate,input=receipt)
                compensations.append(compensate.__name__)
            return dict(status='compensated',failedStep=reserve.__name__,completed=completed,
                        compensations=compensations,compensationsRun=len(compensations))
        completed.append(reserve.__name__)
        if release: undo.append((release,ticket))
    return dict(status='booked',completed=completed,compensationsRun=0)

activities=[fn for pair in steps for fn in pair if fn]
workflows=[book]
