// node scripts/render.mjs motion.html output.mp4 1920 60 4
import puppeteer from 'puppeteer-core'
import {spawn} from 'node:child_process'
import {existsSync} from 'node:fs'
import {once} from 'node:events'
import {pathToFileURL,fileURLToPath} from 'node:url'
const [html='motion.html',out='output.mp4',size='1920',fps='60',samples='4']=process.argv.slice(2)
if(!existsSync(html)||![640,960,1280,1920,3840].includes(+size)||![24,30,60].includes(+fps)||!(/^[1-8]$/).test(samples))throw Error('Check HTML path, width, fps or samples')
const executablePath=[process.env.CHROME_PATH,'/usr/bin/google-chrome','/usr/bin/chromium','/usr/bin/chromium-browser','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(p=>p&&existsSync(p))
if(!executablePath)throw Error('Set CHROME_PATH to Chrome or Chromium')
const browser=await puppeteer.launch({executablePath,args:['--enable-gpu','--enable-unsafe-swiftshader','--disable-background-timer-throttling']})
let ff
try{
 const p=await browser.newPage()
 p.on('pageerror',e=>console.error(e.message))
 const url=pathToFileURL(html);url.searchParams.set('w',size);url.searchParams.set('multi',samples)
 await p.goto(url.href)
 await p.waitForFunction(()=>window.ready===true,{timeout:30000})
 const wave=fileURLToPath(new URL('../assets/mix.wav',import.meta.url))
 ff=spawn(process.env.FFMPEG_PATH||'ffmpeg',['-v','error','-n','-f','image2pipe','-framerate',fps,'-vcodec','mjpeg','-i','pipe:0','-i',wave,'-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','15','-preset','fast','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000','-c:a','aac','-b:a','256k','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']})
 let error
 ff.on('error',e=>{error=e});ff.stdin.on('error',e=>{error=e})
 const done=new Promise(resolve=>ff.on('close',resolve))
 for(let i=0;i<12.5*fps;i++){
  const data=await p.evaluate(t=>window.draw(t),i/fps)
  if(error||ff.exitCode!==null)throw error||Error('Encoder stopped')
  if(!ff.stdin.write(Buffer.from(data,'base64')))await Promise.race([once(ff.stdin,'drain'),done])
 }
 ff.stdin.end()
 if(await done!==0)throw Error('FFmpeg failed. Check that the output name is unused.')
 console.log(out)
}finally{if(ff&&ff.exitCode===null)ff.kill();await browser.close()}