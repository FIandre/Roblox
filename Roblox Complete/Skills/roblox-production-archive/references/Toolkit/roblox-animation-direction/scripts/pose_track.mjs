/**
 * JSON {fps, frames, loop?, channels: {name: [[frame, value, mode?], ...]}}.
 * Number frames from zero. The outgoing mode is hold, linear (default) or
 * ease (smoothstep). Angles ending Deg use unwrapped degrees, e.g. 350→370.
 * Other values are scalars, e.g. translation in studs. Every track starts at
 * zero. Non-loops hold the final key. Loops require a matching seam key at
 * frames, which is checked but never exported. Metadata is ignored.
 *
 * const clip = compilePoseTrack(data, {step: 2})  // twos, still 30 fps
 * const p = clip.sample(seconds * clip.fps)      // step 1 allows subframes
 * rig.reset()                                    // once per frame, before layers
 * rig.neck.rotation.y += p.neckYawDeg * Math.PI / 180
 * rig.waist.position.y += p.waistY
 *
 * node scripts/pose_track.mjs assets/turn.json [--step 2] [--csv]
 * JSON or CSV deltas are signed changes per output frame. For loops, row
 * zero compares against the last rendered pose. Compare incoming/outgoing
 * changes per exposure at the seam for a speed bump or sudden reversal.
 */
function interpolate(keys, frame) {
  let i = 0
  while (i + 1 < keys.length && keys[i + 1][0] <= frame) ++i
  const [start, a, mode] = keys[i]
  if (mode === 'hold' || i + 1 === keys.length) return a
  const [end, b] = keys[i + 1]
  const t = (frame - start) / (end - start)
  return a + (b - a) * (mode === 'ease' ? t * t * (3 - 2 * t) : t)
}

export function compilePoseTrack({ fps, frames, loop = false, channels }, { step = 1 } = {}) {
  if (!Number.isFinite(fps) || fps <= 0 || typeof loop !== 'boolean')
    throw Error('Expected positive fps and boolean loop')
  if (![frames, step].every(n => Number.isSafeInteger(n) && n > 0) || step > frames)
    throw Error('Expected positive integer frames and step, with step <= frames')
  if (loop && frames % step) throw Error('Each exposure must fit evenly into the loop')
  const entries = Object.entries(channels ?? {})
  if (!entries.length) throw Error('Missing channels')
  for (const [name, keys] of entries) {
    if (!/^[A-Za-z][A-Za-z0-9_]*$/.test(name) || !Array.isArray(keys) || !keys.length)
      throw Error('Invalid or empty channel ' + name)
    let last = -1
    for (const key of keys) {
      if (!Array.isArray(key) || key.length < 2 || key.length > 3)
        throw Error(name + ' needs [frame, value, optional mode]')
      const [f, value, mode = 'linear'] = key
      if (!Number.isSafeInteger(f) || f <= last || f > (loop ? frames : frames - 1) ||
          !Number.isFinite(value) || !['linear', 'hold', 'ease'].includes(mode))
        throw Error(name + ' has an invalid or unordered key at frame ' + f)
      last = f
    }
    if (keys[0][0] !== 0) throw Error(name + ' must start at frame zero')
    const diff = keys.at(-1)[1] - keys[0][1]
    const turns = name.endsWith('Deg') ? Math.round(diff / 360) : 0
    if (loop && (last !== frames || Math.abs(diff - turns * 360) > 1e-7))
      throw Error(name + ' needs a matching closure key at frame ' + frames)
  }
  const map = fn => Object.fromEntries(entries.map(([name, keys]) => [name, fn(name, keys)]))
  const poseAt = f => map((_, keys) => interpolate(keys, f))
  const delta = (a, b) => map(name => b[name] - a[name])
  function exposure(f) {
    if (!Number.isFinite(f)) throw Error('Expected a finite frame number')
    if (loop) { f %= frames; if (f < 0) f += frames }
    else f = Math.max(0, Math.min(f, frames - 1))
    return step === 1 ? f : Math.floor(f / step) * step
  }
  const sample = f => poseAt(exposure(f))
  const seam = loop ? {
    incoming: delta(poseAt(frames - step), poseAt(frames)),
    outgoing: delta(poseAt(0), poseAt(step))
  } : null
  function rows() {
    let prev = poseAt(0)
    return Array.from({length: frames}, (_, frame) => {
      const poseFrame = exposure(frame)
      const pose = poseAt(poseFrame)
      const change = frame === 0 && loop ? seam.incoming : delta(prev, pose)
      prev = pose
      return {frame, seconds: frame / fps, poseFrame, pose, delta: change}
    })
  }
  return {fps, frames, step, loop, seam, sample, rows}
}

// Node 22.18+ CLI. Importing in a browser has no file or process side effects.
if (import.meta.main && typeof process !== 'undefined' && process.versions?.node) {
  try {
    const { readFileSync } = await import('node:fs')
    const [file, ...args] = process.argv.slice(2)
    const usage = 'Usage: node pose_track.mjs clip.json [--step N] [--csv]'
    if (!file) throw Error(usage)
    let step = 1, csv = false
    while (args.length) {
      const arg = args.shift()
      if (arg === '--csv') csv = true
      else if (arg === '--step' && args.length) step = Number(args.shift())
      else throw Error(usage)
    }
    const data = JSON.parse(readFileSync(file, 'utf8').replace(/^\uFEFF/, ''))
    const clip = compilePoseTrack(data, {step})
    if (csv) {
      const names = Object.keys(data.channels)
      console.log(['frame', 'seconds', 'poseFrame', ...names.map(k => 'pose_' + k),
        ...names.map(k => 'delta_' + k)].join(','))
      for (const r of clip.rows()) console.log([r.frame, r.seconds, r.poseFrame,
        ...Object.values(r.pose), ...Object.values(r.delta)].join(','))
    } else console.log(JSON.stringify({...clip, rows: clip.rows()}, null, 2))
  } catch (e) {
    console.error(e.message)
    process.exitCode = 1
  }
}
