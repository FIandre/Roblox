// A held-pose edit never changes the delivery clock. See references/motion-tools.md.
import { readFileSync, writeFileSync } from 'node:fs'
import { compilePoseTrack } from './pose_track.mjs'

function checkFrame(f, count) {
  if (!Number.isSafeInteger(f) || f < 0 || f >= count)
    throw Error('Frame ' + f + ' outside 0–' + (count - 1))
}

function frameSet(spec, count) {
  const out = new Set()
  if (spec === undefined) return out
  for (const item of spec.split(',')) {
    if (!/^\d+(-\d+)?$/.test(item)) throw Error('Use a frame or range, e.g. 5,9-12')
    const [a,b=a] = item.split('-').map(Number)
    checkFrame(a,count)
    checkFrame(b,count)
    if (b < a) throw Error('Reversed range ' + item)
    for (let i=a; i<=b; i++) out.add(i)
  }
  return out
}

function timing(track, step, manual, protect) {
  const frames = track.frames
  const selected = new Set(manual)
  for (let f=0;f<frames;f+=step) selected.add(f)
  const cueFrames = Object.keys(track.cues || {}).map(Number)
  const missed = cueFrames.filter(f=>!selected.has(f))
  if (protect) for (const f of missed) selected.add(f)
  let held = 0
  const source = Array.from({length:frames},(_,f)=>selected.has(f)?(held=f):held)
  const lastKey = Math.max(...Object.values(track.channels).map(k=>k.at(-1)[0]))
  return {fps:track.fps,frames,seconds:frames/track.fps,step,protect,
    selected:[...selected].sort((a,b)=>a-b),source,
    missedBeforeProtection:missed,missedAfterProtection:protect?[]:missed,
    lastKey,framesAfterLastKey:Math.max(0,frames-1-lastKey)}
}

// The exported track works with the existing sampler at its default step of 1.
function makeTrack(track, poses, plan) {
  const channels = Object.fromEntries(Object.entries(track.channels).map(([name,keys])=>{
    const out = plan.selected.map(f=>[f,poses[f][name],'hold'])
    if (track.loop) out.push([track.frames,keys.at(-1)[1],'hold'])
    return [name,out]
  }))
  return {...track,channels, exposureFrames:plan.selected}
}

function validateInput(track) {
  const clip = compilePoseTrack(track)
  if (track.cues !== undefined && (!track.cues || typeof track.cues!=='object' || Array.isArray(track.cues)))
    throw Error('cues must map frame numbers to labels')
  for (const [f,label] of Object.entries(track.cues || {})) {
    if (!/^(0|[1-9]\d*)$/.test(f) || typeof label!=='string') throw Error('Invalid cue ' + f)
    checkFrame(Number(f),track.frames)
  }
  return clip
}

export function exposureSheet(track, {step=2, keep, protect=true}={}) {
  const clip = validateInput(track)
  if (!Number.isSafeInteger(step)||step<1||step>track.frames) throw Error('Invalid step')
  const manual=[...frameSet(keep,track.frames)]
  const plan=timing(track,step,manual,protect)
  const poses=Array.from({length:track.frames},(_,i)=>clip.sample(i))
  return {plan,poses,manual,output:makeTrack(track,poses,plan)}
}

if (import.meta.main) {
  try {
    const [file,...args]=process.argv.slice(2)
    const usage='Usage: node scripts/exposure_sheet.mjs clip.json [--step N] [--keep 5,9-12] [--raw] [--track | --html new.html]'
    if (!file) throw Error(usage)
    const opts={}
    let baked=false, html
    while(args.length) {
      const arg=args.shift()
      if(arg==='--step' && args.length) opts.step=Number(args.shift())
      else if(arg==='--keep' && args.length) opts.keep=args.shift()
      else if(arg==='--raw') opts.protect=false
      else if(arg==='--track') baked=true
      else if(arg==='--html' && args.length) html=args.shift()
      else throw Error(usage)
    }
    if(html!==undefined && (baked || !/\.html$/i.test(html))) throw Error(usage)
    const track=JSON.parse(readFileSync(file,'utf8').replace(/^\uFEFF/,''))
    const {plan,poses,manual,output}=exposureSheet(track,opts)
    if (html) {
      const template=readFileSync(new URL('../assets/sheet.template.html',import.meta.url),'utf8')
      const data=JSON.stringify({track,poses,manual,step:plan.step,protect:plan.protect}).replaceAll('<','\\u003c')
      const built=template.replace('/*__TOOL__*/',()=>[timing,makeTrack].join('\n')+'\nconst input = '+data+';')
      writeFileSync(html,built,{flag:'wx'})
    } else console.log(JSON.stringify(baked?output:plan,null,2))
  } catch(e) { console.error(e.message); process.exitCode=1 }
}
