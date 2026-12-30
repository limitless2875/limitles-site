const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const H=__dirname;const out=process.argv[2];
let p=await b.newPage({viewport:{width:2048,height:2048}});await p.goto('file://'+H+'/face.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:H+'/textures/face.png'});
p=await b.newPage({viewport:{width:900,height:1900}});await p.goto('file://'+H+'/ecran.html');await p.evaluate(()=>document.fonts.ready);
for(let i=0;i<=135;i++){const f=i-30;await p.evaluate(f=>set(f),f);if(i==0)await p.waitForTimeout(300);await p.screenshot({path:out+'/e'+String(i).padStart(4,'0')+'.png'})}
await b.close()})()
