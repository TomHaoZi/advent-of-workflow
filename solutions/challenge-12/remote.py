import os

def fuel_sleigh(ctx,loads):
    if loads<0: raise ValueError('Invalid loads')
    return dict(fuelKg=90*loads,fueledBy=os.environ['APP_ID'])

activities=[fuel_sleigh]
