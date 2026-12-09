const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const B=fs.readFileSync('/tmp/fonts/SpaceGrotesknormal-700.ttf').toString('base64');const ff=`@font-face{font-family:'Space Grotesk';font-weight:700;src:url(data:font/ttf;base64,${B})}`;
(async()=>{const b=await chromium.launch();
for(const [src,dst,scale] of JSON.parse(process.argv[2])){
 const svg=fs.readFileSync(src,'utf8');
 const m=svg.match(/width="([\d.]+)" height="([\d.]+)"/);const w=+m[1],h=+m[2];
 const p=await b.newPage({viewport:{width:Math.ceil(w),height:Math.ceil(h)},deviceScaleFactor:scale});
 await p.setContent(`<html><head><style>${ff}body{margin:0}</style></head><body>${svg}</body></html>`);
 await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);
 await p.screenshot({path:dst,omitBackground:true,clip:{x:0,y:0,width:w,height:h}});await p.close();}
await b.close();})();
