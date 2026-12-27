import os,json
from urllib.request import urlopen,Request
from urllib.parse import quote
from datetime import timedelta
from dapr.ext.workflow import RetryPolicy

def retry():
    return RetryPolicy(max_number_of_attempts=3,first_retry_interval=timedelta(seconds=1),
                       backoff_coefficient=2.0,max_retry_interval=timedelta(seconds=3))

def attempt(instance,item):
    # One activity owns each key. Persist before deliberately failing.
    key=f'{instance}:{item}'
    base=os.environ['DAPR_HTTP_ENDPOINT']+'/v1.0/state/statestore'
    with urlopen(base+'/'+quote(key,safe=''),timeout=5) as r:
        n=int(r.read() or b'0')+1
    payload=json.dumps([dict(key=key,value=n)]).encode()
    with urlopen(Request(base,data=payload,headers={'Content-Type':'application/json'}),timeout=5) as r:
        if r.status!=204: raise RuntimeError('State write failed')
    return n
