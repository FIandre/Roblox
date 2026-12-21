import {test} from 'node:test'
import assert from 'node:assert/strict'
import {spawnSync} from 'node:child_process'
import {mkdtempSync, readFileSync, readdirSync, rmdirSync, unlinkSync, writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {fileURLToPath} from 'node:url'
import {analyze, formatShots, formatBrief} from './call-sheet.mjs'

function fixture() {
  const common = {actor: 'Runner', target: 'Exit', landmark: 'Post', direction: 'left', from: 'Wide', to: 'Medium'}
  return {
    title: 'Crossing', cut: 'Timing study', profile: 'test', intent: 'Read a change of mind.',
    fps: 24, frames: 48,
    assets: [
      {id: 'A', decision: 'REUSE', source: 'test/body.json', reference: 'test/look.png',
        companions: ['test/body.bin'], note: 'Keep silhouette.'},
      {id: 'B', decision: 'HOLD', note: 'Which colour?'}
    ],
    takes: [
      {...common, id: 'T1', start: 0, end: 16, why: 'Reveal a closing gate.', assets: ['A'],
        beats: [{frame: 4, cue: 'Gate moves', action: 'Look up.'}, {frame: 7, cue: 'Signal', action: 'Point.'}]},
      {...common, id: 'T2', start: 16, end: 48, why: 'Reveal another way out.', assets: ['A', 'B'],
        beats: [{frame: 16, after: 7, cue: 'Turn', action: 'Shift weight.'}, {frame: 30, after: 25, cue: 'Exit', action: 'Run.'}]}
    ]
  }
}

test('Lighting defaults travel in the brief and yield to project and shot instructions', () => {
  const plan = fixture()
  const shots = formatShots(plan)
  const marks = analyze(plan).frames
  assert.match(formatBrief(plan), /Genshin-inspired cel lighting/)
  plan.lighting = 'Match the monochrome reference.'
  plan.takes[1].lighting = 'Keep this flashback in sepia.'
  const brief = formatBrief(plan)
  assert.ok(brief.includes(plan.lighting))
  assert.doesNotMatch(brief, /Genshin-inspired/)
  assert.match(brief, /Soft Lines/)
  plan.outlines = 'Bold ink contours.'
  assert.doesNotMatch(formatBrief(plan), /Soft Lines/)
  assert.ok(formatBrief(plan).includes(plan.outlines))
  assert.ok(brief.indexOf(plan.takes[1].lighting) > brief.indexOf('### T2'))
  assert.equal(formatShots(plan), shots)
  assert.deepEqual(analyze(plan).frames, marks)
  plan.lighting = ' '
  assert.throws(() => formatBrief(plan), /plan\.lighting/)
  delete plan.lighting
  plan.takes[1].lighting = 42
  assert.throws(() => formatBrief(plan), /T2\.lighting/)
})

test('The two teams share action and camera direction without changing timing or overriding the project', () => {
  const plan = fixture()
  const before = analyze(plan)
  const first = formatBrief(plan)
  for (const item of ['rescue-flow.jpg','rescue-flow.mp4','rescue-flow.md','one continuous move','frozen stride','clear it for the reaction','separate opposing hues','light recovery']) assert.ok(first.includes(item), item)
  assert.match(first, /planted contact/)
  assert.match(first, /screen axis/)
  plan.camera = 'Locked overhead for this rehearsal.'
  const overhead = formatBrief(plan)
  assert.ok(overhead.includes(plan.camera))
  assert.match(overhead, /planted contact/)
  assert.doesNotMatch(overhead, /hold the screen axis|frozen stride/)
  plan.movement = 'Float without ground contact.'
  plan.takes[1].movement = 'Pause by the arch.'
  plan.takes[1].camera = 'Follow the reflection.'
  const changed = formatBrief(plan)
  assert.ok(changed.includes(plan.movement))
  assert.doesNotMatch(changed, /planted contact/)
  for (const key of ['movement','camera']) {
    assert.ok(changed.indexOf(plan.takes[1][key]) > changed.indexOf('### T2'))
    assert.throws(() => formatBrief({...plan, [key]: ' '}), /plan\./)
  }
  assert.deepEqual(analyze(plan), before)
  plan.takes[1].camera = true
  assert.throws(() => formatBrief(plan), /T2\.camera/)
})

test('Review marks include cut pairs, distinct beats, causes and endpoints on a single clock', () => {
  const plan = fixture()
  plan.assets.pop()
  plan.takes[1].assets.pop()
  plan.fps = 23.976
  const report = analyze(plan)
  assert.deepEqual(report.frames, [0, 4, 7, 15, 16, 25, 30, 47])
  assert.deepEqual(report.holds, [])
  assert.deepEqual(report.warnings, [])
  assert.deepEqual(report.batches[0].split(',').map(s => Math.round(Number(s) * plan.fps)), report.frames)
})

test('Hold is local to affected takes and handoff preserves evidence paths', () => {
  const plan = fixture()
  const {warnings, holds} = analyze(plan)
  assert.deepEqual(holds, ['B'])
  assert.equal(warnings.length, 1)
  assert.match(warnings[0], /T2.*B.*HOLD/)
  const brief = formatBrief(plan)
  for (const file of ['test/body.json', 'test/look.png', 'test/body.bin']) assert.ok(brief.includes(file))
  assert.match(brief, /cause f7/)
  plan.takes[1].assets.pop()
  assert.deepEqual(analyze(plan).warnings, [])
})

test('Shot worksheet uses the exclusive end, preserves cue order and quotes CSV text', () => {
  const plan = fixture()
  plan.takes[0].landmark = 'Post, "blue"'
  const [header, a, b, tail] = formatShots(plan).split('\r\n')
  assert.equal(tail, '')
  assert.equal(header.split(',').length, 20)
  assert.match(a, /"Post, ""blue"""/)
  assert.match(a, /f4 Gate moves \| f7 Signal/)
  assert.doesNotMatch(a, /HOLD/)
  assert.equal(b.split(',').length, 20)
  assert.equal(Number(b.split(',')[2]), 2)
  assert.match(b, /HOLD B/)
})

test('Reversals are actor-specific and a documented reset addresses the direction warning', () => {
  const plan = fixture()
  const [a, b] = plan.takes
  b.assets.pop()
  b.direction = 'Right'
  b.why = a.why
  assert.equal(analyze(plan).warnings.length, 2)
  b.reset = 'Both figures cross the post in view.'
  const {warnings} = analyze(plan)
  assert.equal(warnings.length, 1)
  assert.match(warnings[0], /cut reason/)
  delete b.reset
  b.actor = 'Partner'
  assert.equal(analyze(plan).warnings.length, 1)
})

test('Invalid time, dependency and source data raise actionable errors', () => {
  for (const [mutate, error] of [
    [p => p.fps = 0, /fps/],
    [p => p.frames = 47.5, /frames/],
    [p => p.takes[1].start++, /T2.start/],
    [p => p.takes[1].start--, /T2.start/],
    [p => p.takes[1].end--, /last take/],
    [p => p.takes[0].end = 10.5, /T1.end/],
    [p => p.takes[0].beats[1].frame = 16, /ordered frame/],
    [p => p.takes[0].beats.reverse(), /ordered frame/],
    [p => p.takes[1].beats[0].after = 17, /cause/],
    [p => p.takes[1].beats[0].after = -1, /cause/],
    [p => p.takes[0].assets.push('C'), /unknown asset C/],
    [p => p.takes[0].id = 'T2', /duplicate id T2/],
    [p => p.assets[0].id = 'B', /duplicate id B/],
    [p => delete p.assets[0].reference, /A.reference/],
    [p => p.assets[1].decision = 'OK', /REUSE or HOLD/],
    [p => p.takes[0].why = '  ', /T1.why/]
  ]) {
    const plan = fixture()
    mutate(plan)
    assert.throws(() => analyze(plan), error)
  }
})

test('A cut pair at the 24-mark boundary stays together and review batches round-trip', () => {
  const plan = fixture()
  plan.takes[0].end = plan.takes[1].start = 24
  for (const t of plan.takes) {
    t.beats = Array.from({length: 24}, (_, i) => ({frame: t.start + i, cue: 'Step', action: 'Move.'}))
  }
  const {frames, batches} = analyze(plan)
  const ids = batches.map(line => line.split(',').map(s => Math.round(Number(s) * plan.fps)))
  assert.ok(ids.every(batch => batch.length <= 24))
  assert.deepEqual(ids[1].slice(0, 2), [23, 24])
  assert.deepEqual(ids.flat(), frames)
})

test('CLI validates without producing files and refuses to overwrite an existing folder', t => {
  const dir = mkdtempSync(join(tmpdir(), 'call-sheet-'))
  const input = join(dir, 'plan.json'), output = join(dir, 'review')
  const names = ['brief.md', 'review.txt', 'shots.csv']
  t.after(() => {
    for (const file of names) unlinkSync(join(output, file))
    rmdirSync(output)
    unlinkSync(input)
    rmdirSync(dir)
  })
  const script = fileURLToPath(new URL('./call-sheet.mjs', import.meta.url))
  const run = (...args) => spawnSync(process.execPath, [script, input, ...args], {encoding: 'utf8', windowsHide: true})
  const plan = fixture()
  writeFileSync(input, '\uFEFF' + JSON.stringify(plan))
  const check = run()
  assert.equal(check.status, 0, check.stderr)
  assert.deepEqual(JSON.parse(check.stdout), analyze(plan))
  assert.deepEqual(readdirSync(dir), ['plan.json'])
  const write = run(output)
  assert.equal(write.status, 0, write.stderr)
  assert.deepEqual(readdirSync(output).sort(), names)
  assert.equal(readFileSync(join(output, 'review.txt'), 'utf8').trim(), analyze(plan).batches.join('\n'))
  writeFileSync(join(output, 'brief.md'), 'Keep this text.')
  const repeat = run(output)
  assert.equal(repeat.status, 1)
  assert.match(repeat.stderr, /exists/)
  assert.equal(readFileSync(join(output, 'brief.md'), 'utf8'), 'Keep this text.')
})
