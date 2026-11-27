/* Render an audio-length JIZURA project. Dependencies are configured by the host. */
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require(process.env.PLAYWRIGHT_CORE || 'playwright-core');

async function main() {
  const out = path.resolve(process.argv[2]);
  const spec = JSON.parse(fs.readFileSync(path.join(out,'编排.json')));
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_BIN,headless:true,args:["--disable-gpu","--disable-background-timer-throttling","--disable-renderer-backgrounding"]});
  try {
    const page = await browser.newPage({acceptDownloads:true});
    await page.route(/^https?:/, route=>route.abort());
    await page.goto(pathToFileURL(path.join(process.env.JIZURA_ROOT,'dev/www/t_sample.html')).href);
    await page.addScriptTag({path:path.join(process.env.JIZURA_ROOT,'vendor/mp4-muxer.min.js')});
    const project = await page.evaluate(s=>{
      const p=Object.assign(J.defaultProject(),s.project);
      Object.assign(p.fx,{flash:false,hud:'off',hideNo:true,hideTime:true,glitch:.12,chroma:.16,texture:.28});
      p.timing.snap=false;
      p.timing.lineTimes=s.times;
      p.timing.tail=0;
      window.production={p,plan:J.plan(p,{duration:s.duration})};
      return p;
    },spec);
    fs.writeFileSync(path.join(out,'字幕.jizura.json'),JSON.stringify(project));
    const {spawn}=require('node:child_process');
    const target=path.join(out,'画面.partial.mp4');
    const ff=spawn('ffmpeg',['-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate','12','-i','-','-c:v','h264_videotoolbox','-b:v','5000k','-pix_fmt','yuv420p','-r','24',target],{stdio:['pipe','ignore','inherit']});
    const exit=new Promise(resolve=>ff.on('close',resolve));
    const total=Math.ceil(spec.duration*12);
    try {
      for(let i=0;i<total;i++){
        const jpg=await page.evaluate(i=>{
          const s=window.production;
          if(!s.r){s.r=new J.Renderer();s.canvas=document.createElement('canvas');s.canvas.width=1920;s.canvas.height=1080;s.ctx=s.canvas.getContext('2d');}
          s.r.frame(s.ctx,s.plan,i/12,{scale:1});
          return s.canvas.toDataURL('image/jpeg',.93).split(',')[1];
        },i);
        if(!ff.stdin.write(Buffer.from(jpg,'base64')))await new Promise(r=>ff.stdin.once('drain',r));
        if(i%240===0)fs.writeFileSync(path.join(out,'渲染进度.json'),JSON.stringify({frames:i,total,updated:new Date()}));
      }
    } finally {ff.stdin.end();}
    if(await exit)throw Error('Video encoding failed');
    fs.renameSync(target,path.join(out,'画面.mp4'));
  } finally {await browser.close();}
}
main().catch(err=>{console.error(err);process.exitCode=1;});
