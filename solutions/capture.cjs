const {chromium}=require('playwright');
(async()=>{
 const b=await chromium.launch();
 try {
 const p=await b.newPage({viewport:{width:1600,height:1250}});
 await p.route('**/*',r=>new URL(r.request().url()).hostname==='127.0.0.1'?r.continue():r.abort());
 const root=process.argv[2], label=process.argv[3]||'run';
 if(label==='apps'){
   await p.goto('http://127.0.0.1:9090');
   await p.getByText(root.endsWith('11')?'southern-workshop':'hangar',{exact:true}).first().waitFor({timeout:8000});
   await p.waitForTimeout(900);
   console.log((await p.locator('body').innerText()).split('COMPONENTS LOADED').pop().slice(0,400));
   await p.screenshot({path:root+'/apps.png'});
   return;
 }
 const data=JSON.parse(require('fs').readFileSync(root+'/'+label+'.json'));
 await p.goto('http://127.0.0.1:9090/workflows');
 await p.getByText(data.instance_id,{exact:true}).first().click({timeout:6000});
 await p.waitForTimeout(1000);
 const history=(await p.locator('body').innerText()).split('EVENT HISTORY').pop().split('Back to the list')[0];
 if(!history.includes('ExecutionStarted')) throw Error('No history');
 const count=Number(history.match(/(\d+) events/)[1]);
 await p.setViewportSize({width:1600,height:Math.min(6400,1600+count*56)});
 await p.waitForTimeout(300);
 await p.getByText(/event history/i,{exact:true}).last().evaluate(e=>e.scrollIntoView({block:'center'}));
 console.log(data.instance_id,count,history.match(/TaskScheduled|TaskFailed|TimerFired|EventRaised|SubOrchestrationInstanceCreated/g)); await p.screenshot({path:root+'/'+label+'.png'});
 } finally {await b.close()}
})();
