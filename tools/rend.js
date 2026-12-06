const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const {spawn}=require('child_process');const srv=spawn('python3',['-m','http.server','8095','--directory','/home/user/bpw']);await new Promise(r=>setTimeout(r,800));
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage();p.on('console',m=>console.log('pg',m.text()));await p.goto('http://localhost:8095/render.html');
const out=await p.evaluate(async()=>{const o=await run();for(const k in o){delete o[k].data}return o});
fs.writeFileSync('/home/user/bpw/sprites.json',JSON.stringify(out));console.log(Object.keys(out).length);await b.close();srv.kill()})();
