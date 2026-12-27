import json, time, subprocess, sys
from pathlib import Path
from urllib.request import Request,urlopen
from datetime import datetime,timezone

root=Path('challenge-08')
def call(path,data=None):
    request=Request('http://127.0.0.1:36440'+path,data=None if data is None else json.dumps(data).encode(),headers={'Content-Type':'application/json'})
    with urlopen(request,timeout=10) as r:
        result=json.load(r)
        status=result.get('runtime_status',result.get('instance_id',''))
        entry=[datetime.now(timezone.utc).isoformat(),request.get_method(),path,data,r.status,status,result.get('serialized_custom_status')]
        with (root/'calls.jsonl').open('a') as f: print(json.dumps(entry),file=f)
        print(*entry,flush=True)
        return result

def wait(path,marker):
    for _ in range(90):
        obj=call(path)
        if marker in [obj['runtime_status'],obj['serialized_custom_status']]: return obj
        if obj['runtime_status']=='FAILED': raise RuntimeError(obj)
        time.sleep(1)
    raise TimeoutError(marker)

def record(path,label):
    obj=wait(path,'COMPLETED')
    obj['output']=json.loads(obj.pop('serialized_output'))
    assert obj['output']['status']=='launched' and obj['output']['stagesCompleted']==4
    (root/(label+'.json')).write_text(json.dumps(obj,indent=2)+'\n')
    subprocess.run(['node','capture.cjs',str(root),label],check=True)
    return obj

if __name__=='__main__':
    (root/'calls.jsonl').write_text('')
    probe=call('/start',json.loads((root/'input.json').read_text()))['statusUrl']
    wait(probe,'holding')
    call(probe+'/terminate',{})
    wait(probe,'TERMINATED')
    call(probe+'/purge',{})
    url=call('/start',json.loads((root/'input.json').read_text()))['statusUrl']
    wait(url,'holding')
    call(url+'/pause',{})
    wait(url,'SUSPENDED')
    call(url+'/resume',{})
    wait(url,'awaiting decision')
    call(url+'/go-no-go',{'decision':'go'})
    original=record(url,'original')
    points=[i for i,t,n in original['events'] if 'CREATED' in t and n=='stage']
    other=call(url+'/rerun',dict(eventId=points[-1]))['statusUrl']
    record(other,'rerun')
    for path in [other,url]: call(path+'/purge',{})
