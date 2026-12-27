import os, subprocess, socket, time, sys
from pathlib import Path
os.environ['DEVDASHBOARD_TELEMETRY_OPTOUT']='true'
host = '127.0.0.1'
children=[]
def launch(binary,args,log=None,**env):
    with open('.local/'+(log or binary)+'.log','w') as output:
        children.append(subprocess.Popen([binary,*args.split()],stdout=output,stderr=subprocess.STDOUT,env=dict(os.environ,**env)))

day=int(sys.argv[1]) if len(sys.argv)>1 else 1
remote={11:'southern-workshop',12:'hangar'}.get(day)
apps=['station',remote] if remote else ['letter-station']
for port in [9090,*range(36410,36414),*[36421+10*j+k for j in range(len(apps)) for k in range(3)]]:
    with socket.socket() as s: s.bind((host,port))
try:
    launch('scheduler','--listen-address 127.0.0.1 --port 36410 --healthz-listen-address 127.0.0.1 --healthz-port 36411 --enable-metrics=false --etcd-client-port 36412 --etcd-initial-cluster dapr-scheduler-server-0=http://127.0.0.1:36413 --etcd-data-dir .local/etcd --placement-enabled --override-broadcast-host-port 127.0.0.1:36410')
    time.sleep(2)
    for j,name in enumerate(apps):
        port=36421+j*10
        config=' --config challenge-10/config.yaml' if day==10 else ''
        launch('daprd',f'--app-id {name} --resources-path components --dapr-listen-addresses 127.0.0.1 --dapr-http-port {port} --dapr-grpc-port {port+1} --dapr-internal-grpc-port {port+2} --dapr-internal-grpc-listen-address 127.0.0.1 --enable-metrics=false --scheduler-host-address 127.0.0.1:36410'+config,'daprd-'+name)
    launch('diagrid-dev-dashboard','--bind 127.0.0.1 --mode dapr-run --no-open --no-promotion --verbose')
    if remote:
        time.sleep(3)
        for j,name in enumerate(apps):
            port=36421+10*j
            launch(sys.executable,f'worker.py {day}','worker-'+name,APP_ID=name,
                   DAPR_HTTP_PORT=str(port),DAPR_GRPC_PORT=str(port+1),
                   DAPR_HTTP_ENDPOINT=f'http://127.0.0.1:{port}',DAPR_GRPC_ENDPOINT=f'127.0.0.1:{port+1}')
    for _ in range(1800):
        if any(p.poll()!=None for p in children) or Path('.local/stop').exists(): break
        time.sleep(1)
finally:
    for p in children[::-1]:
        if p.poll()==None: p.terminate()
        try: p.wait(5)
        except subprocess.TimeoutExpired: p.kill()
    Path('.local/stop').unlink(missing_ok=True)
