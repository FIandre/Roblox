// Use import {analyze, formatShots, formatBrief} for previews, or pass a plan to Node.
const header = 'Shot,In seconds,Out seconds exclusive,FPS,Story cue,Actor,Target,Landmark,Screen direction,Start framing,End framing,Anticipation,Contact,Recovery,Face decal,Power colour,Sound cue,Subtitle clearance,Cut reason,Review status'
const optional = {
  movement: 'Shot movement', camera: 'Shot camera', reset: 'Reorientation', anticipation: 'Anticipation', contact: 'Contact',
  recovery: 'Recovery', face: 'Face decal', colour: 'Power colour', lighting: 'Shot lighting', outlines: 'Shot outlines', sound: 'Sound cue',
  subtitle: 'Subtitle clearance', question: 'Director’s check', status: 'Review status as supplied'
}

function requireThat(valid, where, reason) {
  if (!valid) throw new Error(`${where} — ${reason}`)
}
function object(value, path) {
  requireThat(value && typeof value === 'object' && !Array.isArray(value), path, 'expected an object')
}
function list(value, path, needItems = false) {
  requireThat(Array.isArray(value) && (!needItems || value.length), path,
    needItems ? 'expected a nonempty array' : 'expected an array')
}
function label(value, path) {
  requireThat(typeof value === 'string' && value.trim(), path, 'expected nonempty text')
}
function fields(value, path, names) {
  object(value, path)
  for (const key of names) label(value[key], path + '.' + key)
}
function index(items, path) {
  const seen = new Set()
  for (const [i, item] of items.entries()) {
    fields(item, `${path}[${i}]`, ['id'])
    requireThat(!seen.has(item.id), path, 'duplicate id ' + item.id)
    seen.add(item.id)
  }
  return seen
}
const normal = text => text.trim().toLowerCase().replace(/\s+/g, ' ')
const seconds = (frame, fps) => String(frame / fps)

// The existing FFmpeg review tool takes at most 24 marks. Keep both sides of
// a cut in the same sheet if a batch boundary would fall between them.
function reviewBatches(frames, cuts, fps) {
  const result = []
  for (let start = 0; start < frames.length;) {
    const limit = Math.min(start + 24, frames.length)
    let end = limit
    while (end > start && cuts.has(frames[end])) end--
    if (end === start) end = limit  // More than 24 consecutive single-frame cuts.
    result.push(frames.slice(start, end).map(f => seconds(f, fps)).join(','))
    start = end
  }
  return result
}

export function analyze(plan) {
  fields(plan, 'plan', ['title', 'cut', 'profile', 'intent'])
  for (const field of ['movement', 'camera', 'lighting', 'outlines']) {
    if (plan[field] !== undefined) label(plan[field], 'plan.' + field)
  }
  const {fps, frames: count, assets, takes} = plan
  requireThat(Number.isFinite(fps) && fps > 0, 'fps', 'expected a positive frame rate')
  requireThat(Number.isSafeInteger(count) && count > 0, 'frames', 'expected a positive integer')
  requireThat(Number.isFinite(count / fps), 'fps', 'duration must be finite')
  list(assets, 'assets')
  list(takes, 'takes', true)
  const known = index(assets, 'assets')
  index(takes, 'takes')
  const held = new Set()
  for (const asset of assets) {
    const path = 'Asset ' + asset.id
    const hold = asset.decision === 'HOLD'
    requireThat(hold || asset.decision === 'REUSE', path + '.decision', 'expected REUSE or HOLD')
    if (hold) held.add(asset.id)
    label(asset.note, path + '.note')
    for (const key of ['source', 'reference']) {
      if (!hold || asset[key] !== undefined) label(asset[key], path + '.' + key)
    }
    if (!hold || asset.companions !== undefined) {
      list(asset.companions, path + '.companions')
      asset.companions.forEach((v, i) => label(v, path + '.companions[' + i + ']'))
    }
  }

  const warnings = [], marks = new Set(), cuts = new Set()
  let prev
  for (const take of takes) {
    const path = 'Take ' + take.id
    fields(take, path, ['actor', 'target', 'landmark', 'direction', 'from', 'to', 'why'])
    if (take.title !== undefined) label(take.title, path + '.title')
    for (const key of Object.keys(optional)) {
      if (take[key] !== undefined) label(take[key], path + '.' + key)
    }
    const {start, end} = take
    const next = prev?.end ?? 0
    requireThat(start === next, path + '.start', `expected frame ${next} for continuous coverage`)
    requireThat(Number.isSafeInteger(end) && end > start && end <= count, path + '.end',
      `expected an exclusive integer frame after ${start} and at most ${count}`)
    marks.add(start).add(end - 1)
    if (prev) {
      cuts.add(start)
      const old = normal(prev.direction), now = normal(take.direction)
      if (!take.reset && normal(prev.actor) === normal(take.actor) &&
          ((old === 'left' && now === 'right') || (old === 'right' && now === 'left'))) {
        warnings.push(`${path} reverses ${take.actor} from ${old} to ${now}. Check the landmark or record a reset.`)
      }
      if (normal(take.why) === normal(prev.why)) {
        warnings.push(`${path} repeats the cut reason from ${prev.id}. Test the exchange as one take.`)
      }
    }
    list(take.assets, path + '.assets')
    for (const id of new Set(take.assets)) {
      label(id, path + '.assets')
      requireThat(known.has(id), path + '.assets', 'unknown asset ' + id)
      if (held.has(id)) warnings.push(`${path} uses ${id} on HOLD. Pause only that asset.`)
    }
    list(take.beats, path + '.beats', true)
    let earliest = start
    for (const [i, beat] of take.beats.entries()) {
      const where = `${path}.beats[${i}]`
      fields(beat, where, ['cue', 'action'])
      const {frame, after} = beat
      requireThat(Number.isSafeInteger(frame) && frame >= earliest && frame < end,
        where + '.frame', `expected an ordered frame from ${earliest} to ${end - 1}`)
      marks.add(frame)
      earliest = frame
      if (after !== undefined) {
        requireThat(Number.isSafeInteger(after) && after >= 0 && after <= frame,
          where + '.after', `the cause must be at or before frame ${frame} within the film`)
        marks.add(after)
      }
    }
    prev = take
  }
  requireThat(prev.end === count, 'takes', `last take must end at exclusive frame ${count}`)
  const frames = Array.from(marks).sort((a, b) => a - b)
  return {warnings, frames, batches: reviewBatches(frames, cuts, fps), holds: [...held]}
}

function csvCell(value) {
  let cell = String(value ?? '')
  if (/^\s*[=+@-]/.test(cell)) cell = "'" + cell
  return /[",\r\n]/.test(cell) ? '"' + cell.replaceAll('"', '""') + '"' : cell
}
export function formatShots(plan) {
  const {holds} = analyze(plan)
  const lines = [header]
  for (const t of plan.takes) {
    const held = t.assets.filter(id => holds.includes(id))
    const status = [t.status || 'Plan', held.length && 'HOLD ' + held.join(', ')].filter(Boolean).join(' / ')
    const story = t.beats.map(b => `f${b.frame} ${b.cue}`).join(' | ')
    lines.push([t.id, seconds(t.start, plan.fps), seconds(t.end, plan.fps), plan.fps, story,
      t.actor, t.target, t.landmark, t.direction, t.from, t.to, t.anticipation, t.contact,
      t.recovery, t.face, t.colour, t.sound, t.subtitle, t.why, status].map(csvCell).join(','))
  }
  return lines.join('\r\n') + '\r\n'
}

export function formatBrief(plan) {
  const {warnings, frames, batches, holds} = analyze(plan)
  const movement = plan.movement ?? 'Show the push-off, travel, planted contact and recovery. Stagger approaches from separate lanes. Tie the brief accent to contact, send pressure outward and clear it for the reaction. Let each result start the next move.'
  const camera = plan.camera ?? 'Follow the gaze in one continuous move. Widen before an entrance, hold the screen axis and keep a landmark visible. Ease aim, position and lens together into the landing. Check both joins for skipped poses or a frozen stride.'
  const lighting = plan.lighting ?? 'Use Genshin-inspired cel lighting. Key the lead warmly against cooler shade. Ground contact in rich blue-violet shadows. Keep the rim selective and glow local. In a dark field preserve the eyes and separate opposing hues. Check light recovery after the burst. See roblox-animation-direction/references/genshin-lighting.md.'
  const outlines = plan.outlines ?? 'Use Soft Lines once on the clean picture. Keep eyes and costume details clear. Add crisp titles and subtitles afterward.'
  const lines = [
    '# ' + plan.title, '', `**${plan.cut}** · ${plan.profile} · ${plan.fps} fps · ${plan.frames} frames`, '',
    plan.intent, '',
    'This plan records supplied decisions. It grants no approvals. Verify the sources, visual references and actual cut separately.',
    '', '## Narration', '',
    'Follow Departments/Audio/Memory.md. Never remove or shorten narration without the owner’s explicit prior approval, even in review cuts. Preserve every word, cadence and intentional pause. Record any approved changes in the handoff and check the export against the supplied takes and captions.',
    '', '## Movement and camera', '',
    movement, '', camera, '',
    'Both teams should review the route, contact and response at delivery speed. See r6-film-director/references/rescue-flow.md, r6-film-director/assets/rescue-flow.mp4 and rescue-flow.jpg. Use this project’s timing, assets and shot instructions.',
    '', plan.lighting === undefined ? '## Default lighting' : '## Project lighting', '', lighting, '',
    '', plan.outlines === undefined ? '## Default outlines' : '## Project outlines', '', outlines, '',
    'Follow shot-specific directions where supplied. Preserve locked footage and approved assets. Compare the same pose before and after lighting, then both sides of each cut at delivery size.',
    '', '## Asset review', '',
    'Check each source with its companions against the named cut. Pass this register to animation. Keep work on independent elements moving.', ''
  ]
  for (const decision of ['HOLD', 'REUSE']) {
    const group = plan.assets.filter(a => a.decision === decision)
    if (!group.length) continue
    lines.push('### ' + decision, '')
    for (const a of group) {
      const uses = plan.takes.filter(t => t.assets.includes(a.id)).map(t => t.id)
      lines.push(`**${a.id}** · ${uses.length ? uses.join(', ') : 'No assigned take'}`, '', a.note, '')
      if (a.source) lines.push('- Source `' + a.source + '`')
      if (a.reference) lines.push('- Visual reference `' + a.reference + '`')
      for (const file of a.companions ?? []) lines.push('- Companion `' + file + '`')
      lines.push('')
    }
  }
  lines.push('## Animation and camera', '', 'Frames start at zero. The ranges below include the last displayed frame.', '')
  for (const t of plan.takes) {
    const dependencies = t.assets.map(id => (holds.includes(id) ? 'HOLD ' : 'REUSE ') + id)
    lines.push(`### ${t.id}${t.title ? ' · ' + t.title : ''} · f${t.start}–${t.end - 1}`, '',
      `**${t.actor}** → ${t.target} · ${t.direction} · ${t.landmark}`, '',
      `${t.from} → ${t.to}`, '', `**Purpose** — ${t.why}`, '')
    if (dependencies.length) lines.push(dependencies.join(' · '), '')
    for (const b of t.beats) {
      const cause = b.after === undefined ? '' : ` (cause f${b.after})`
      lines.push(`- **f${b.frame}** ${b.cue}${cause} — ${b.action}`)
    }
    for (const [key, name] of Object.entries(optional)) {
      if (t[key]) lines.push(`- ${name} — ${t[key]}`)
    }
    lines.push('')
  }
  lines.push('## Review', '')
  for (const warning of warnings) lines.push('- ' + warning)
  lines.push('', `Compare ${frames.length} planned frames across ${batches.length} review sheet(s). Use each line of review.txt with a fresh output name.`, '',
    'Watch the cut silently at phone size, then replay it with sound and captions. Record the evidence and unresolved decisions in the film notes.', '')
  return lines.join('\n')
}

async function main(args) {
  const {readFileSync, mkdirSync, writeFileSync} = await import('node:fs')
  const {join} = await import('node:path')
  const [input, dir] = args
  if (!input || args.length > 2) throw new Error('Usage: node call-sheet.mjs plan.json [new-output-folder]')
  const plan = JSON.parse(readFileSync(input, 'utf8').replace(/^\uFEFF/, ''))
  const report = analyze(plan)
  if (dir !== undefined) {
    const files = {
      'shots.csv': formatShots(plan),
      'review.txt': report.batches.join('\n') + '\n',
      'brief.md': formatBrief(plan)
    }
    try {
      mkdirSync(dir)
    } catch (err) {
      if (err.code === 'EEXIST') throw new Error('Output exists. Use a new output folder.')
      throw err
    }
    for (const [name, body] of Object.entries(files)) writeFileSync(join(dir, name), body, {flag: 'wx'})
  }
  console.log(JSON.stringify(report, null, 2))
}
if (import.meta.main) {
  main(process.argv.slice(2)).catch(err => {
    console.error(err.message)
    process.exitCode = 1
  })
}
