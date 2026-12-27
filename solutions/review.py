import json
from pathlib import Path

notes=[
'The extracted catalogue order feeds the score lookup, then gift assignment.',
'All six activities are scheduled before the join. Only good toys contribute weight.',
'Run A uses the operator event. Run B waits for the durable ten-second timeout.',
'Each generation reads one row. The final screenshot shows the short fresh history.',
'The parent combines three district children in input order.',
'Retry counters use SQLite through the Dapr state API. SupplierClosed is a dedicated exception and the order has no retry policy.',
'Each successful reservation adds its release receipt to a stack. The exhausted pilot assignment triggers reverse-order releases.',
'POST /start, GET status, POST pause, GET suspended, POST resume, GET until awaiting decision, POST go-no-go with go, GET completed and capture. POST rerun from event 7, GET completed and capture. POST purge on rerun then original. A separate launch exercised terminate, status and purge. See calls.jsonl.',
'The v1 process exited with its instance waiting. The v2 process registered both versions, observed v1 running after restart and sent dispatch to both. See deployment.log.',
'The sidecar loads config.yaml with a maximum of three assemble activities. Each crate owns its retry keys.',
'station scheduled paint and quality_check on southern-workshop. I sent shipment-confirmed before timeout using the SDK management client.',
'The launch uses fan-out/fan-in, child workflows, task chaining, retries and an external event. station scheduled fuel_sleigh on hangar. SDK calls in order were start, status, pause, status, resume, status, raise go-no-go with go, status. See management.log.'
]
lines=['# Local review packet','','Python with Codex assistance throughout. Only Dapr OSS evidence is included. Each section corresponds to one submission. Attach the PNG files directly and include the output shown below.']
for n,note in enumerate(notes,1):
    folder=Path(f'challenge-{n:02}')
    labels={3:['operator','timeout'],8:['original','rerun'],9:['v1','v2']}.get(n,['run'])
    if n==9:
        iid=json.loads((folder/'v1.json').read_text())['instance_id']
        sent=next(l.split()[0] for l in (folder/'deployment.log').read_text().splitlines() if 'Sent dispatch '+iid in l)
        note+=f' The in-flight instance was {iid}. I sent dispatch at {sent}.'
    lines+=['',f'## [{folder}]({folder}) · [Official brief](https://github.com/diagrid-labs/advent-of-workflow/issues/{n+7})','',note,'']
    if n>=11: lines+=[f'[Both apps running]({folder}/apps.png)','']
    for name in labels:
        data=json.loads((folder/(name+'.json')).read_text())
        lines+=[f"[{name} · {data['instance_id']}]({folder}/{name}.json) · [Event History]({folder}/{name}.png)",'','```json',json.dumps(data['output'],indent=2),'```','']
Path('REVIEW.md').write_text('\n'.join(lines))
