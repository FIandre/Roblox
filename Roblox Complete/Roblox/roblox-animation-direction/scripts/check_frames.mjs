// Node 22.18+. Preflight a display-ready Blender PNG sequence before encoding.
// A range is inclusive. No files are written. Exit status 2 means repair frames.
import { readFileSync } from 'node:fs'
import { basename } from 'node:path'
import { crc32 } from 'node:zlib'

function inspectPng(b) {
  if (b.subarray(0,8).toString('hex') !== '89504e470d0a1a0a') throw Error('invalid PNG signature')
  let format, data = false
  for (let p = 8; p + 12 <= b.length;) {
    const size = b.readUInt32BE(p)
    const type = b.toString('ascii',p+4,p+8)
    const end = p + size + 8
    if (end + 4 > b.length) throw Error('truncated chunk')
    if (crc32(b.subarray(p+4,end)) !== b.readUInt32BE(end)) throw Error('invalid chunk checksum')
    if (p === 8) {
      if (type !== 'IHDR' || size !== 13) throw Error('invalid header')
      const width = b.readUInt32BE(16), height = b.readUInt32BE(20)
      if (!width || !height) throw Error('empty image')
      format = {width, height, bits: b[24], colorType: b[25]}
    }
    if (type === 'IDAT' && size) data = true
    if (type === 'IEND') {
      if (!data || size || end+4 !== b.length) throw Error('unexpected PNG end')
      return format
    }
    p = end + 4
  }
  throw Error('missing end chunk')
}

function ranges(numbers) {
  const groups = []
  for (const f of numbers) {
    if (groups.at(-1)?.[1] === f-1) groups.at(-1)[1] = f
    else groups.push([f,f])
  }
  return groups
}

export function checkFrames(pattern, start, end, fps) {
  const base = basename(pattern)
  const token = base.match(/#+/g)
  if (token?.length !== 1 || !/\.png$/i.test(pattern) ||
      ![start,end].every(Number.isSafeInteger) || start < 0 || end < start ||
      !Number.isFinite(fps) || fps <= 0)
    throw Error('Usage: node check_frames.mjs "path/shot_####.png" first last fps')
  const problems = new Map(), formats = new Map()
  for (let f = start; f <= end; f++) {
    const name = pattern.slice(0,-base.length) + base.replace(token[0], String(f).padStart(token[0].length,'0'))
    try {
      const format = inspectPng(readFileSync(name))
      const key = JSON.stringify(format)
      if (!formats.has(key)) formats.set(key, {format, frames: []})
      formats.get(key).frames.push(f)
    } catch (error) {
      const reason = error.code === 'ENOENT' ? 'missing' : error.code || error.message
      if (!problems.has(reason)) problems.set(reason, [])
      problems.get(reason).push(f)
    }
  }
  return {
    ok: !problems.size && formats.size === 1, start, end, fps,
    expectedFrames: end-start+1, durationSeconds: (end-start+1)/fps,
    formats: Array.from(formats.values(), x => ({...x.format, ranges:ranges(x.frames)})),
    problems: Object.fromEntries(Array.from(problems, ([reason, frames])=>[reason,ranges(frames)]))
  }
}

if (import.meta.main) {
  try {
    const [pattern='', start, end, fps] = process.argv.slice(2)
    const result = checkFrames(pattern, Number(start), Number(end), Number(fps))
    console.log(JSON.stringify(result,null,2))
    if (!result.ok) process.exitCode = 2
  } catch (error) {
    console.error(error.message)
    process.exitCode = 1
  }
}
