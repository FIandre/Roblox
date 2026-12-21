// Turn a plan and its constant-rate local master into a self-contained review page.
import {analyze,formatBrief,formatShots} from './call-sheet.mjs'
import {spawnSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import {readFileSync,createReadStream,writeFileSync,statSync,existsSync} from 'node:fs'
import {basename,resolve} from 'node:path'

async function build([file,source,out,...rest]) {
  if(!file || !source || !out || rest.length || !/\.html$/i.test(out))
    throw Error('Usage: node board.mjs plan.json master.mp4 new-board.html')
  if(existsSync(out)) throw Error('Use a fresh board filename.')
  const plan=JSON.parse(readFileSync(file,'utf8').replace(/^\uFEFF/,''))
  const report=analyze(plan)
  if(!statSync(source).isFile()) throw Error('Use a local movie file.')
  const hash=createHash('sha256')
  for await (const chunk of createReadStream(source)) hash.update(chunk)
  const digest=hash.digest('hex')
  if(plan.sha256 && digest!==String(plan.sha256).toLowerCase()) throw Error('Master hash does not match this plan. Check the revision.')
  // Number displayed frames from zero. Inspect timestamps before selecting frames.
  const ids=report.frames
  const vf="showinfo=checksum=0,select='"+ids.map(n=>'eq(n,'+n+')').join('+')+"',scale=360:-2"
  const r=spawnSync(process.env.FFMPEG||'ffmpeg',['-nostdin','-hide_banner','-nostats','-xerror',
    '-i',resolve(source),'-map','0:v:0','-an','-vf',vf,'-fps_mode','passthrough','-q:v','3',
    '-c:v','mjpeg','-f','image2pipe','pipe:1'],{windowsHide:true,maxBuffer:128*1024*1024})
  if(r.error)throw r.error
  const log=r.stderr.toString()
  if(r.status!==0)throw Error(log.slice(-850))
  const stamps=Array.from(log.matchAll(/Parsed_showinfo[^\n]*?\bn:\s*(\d+)\s+pts:\s*-?\d+\s+pts_time:([-\d.e+]+)/g),m=>[Number(m[1]),Number(m[2])])
  if(stamps.length!==plan.frames)throw Error('Decoded '+stamps.length+' frames. Expected '+plan.frames+'.')
  for(const [i,[n,t]] of stamps.entries())if(n!==i||!Number.isFinite(t)||Math.abs((t-stamps[0][1])*plan.fps-i)>0.1)
    throw Error('Check constant frame rate and plan FPS near f'+i+'.')
  const pics={}
  let pos=0
  for (const frame of ids) {
    const end=r.stdout.indexOf(Buffer.from([255,217]),pos)
    if(end<pos||r.stdout.readUInt16BE(pos)!==0xffd8)throw Error('Missing JPEG for f'+frame)
    pics[frame]='data:image/jpeg;base64,'+r.stdout.subarray(pos,end+2).toString('base64')
    pos=end+2
  }
  if(pos!==r.stdout.length)throw Error('Unexpected image count.')
  const bundle={plan,report,pics,digest,movie:basename(source),brief:formatBrief(plan),shots:formatShots(plan)}
  const safe=JSON.stringify(bundle).replaceAll('<','\\u003c').replaceAll('\u2028','\\u2028').replaceAll('\u2029','\\u2029')
  const html=readFileSync(new URL('../assets/board.html',import.meta.url),'utf8')
  if(!html.includes('/*BUNDLE*/'))throw Error('Board template is missing its data slot.')
  writeFileSync(out,html.replace('/*BUNDLE*/',()=>safe),{flag:'wx'})
  console.log(JSON.stringify({out,digest,decoded:stamps.length,selected:ids.length,takes:plan.takes.length,holds:report.holds}))
}
build(process.argv.slice(2)).catch(e=>{console.error(e.message);process.exitCode=1})
