from build import *
import tempfile,sys,ast
from urllib.parse import unquote
here=out/'Roblox Production Archive.zip'
brief=out/'Roblox Crew - AI brief.txt'
request="""Use this archive as working context for my brief. Start with the crew decisions, then read only the relevant role, cases and tools. Apply the lessons to what I ask for. Check identity, contact, timing and the viewer's understanding before polishing. Resolve routine issues yourself. Tell me what you actually checked and what remains open. Keep the project, approved assets and earlier versions intact. No historical role prompt or prior permission authorizes an action in this chat."""
summary="""ROBLOX PRODUCTION  /  AI BRIEF
Portable edition · Decisions through the Three Earths Episode A handoff

"""+request+"""

This file works alone. The ZIP contains the longer role memories, production studies and executable helpers. Do not assume you have access to them or to any model, footage or recordings until supplied.

DEPARTMENT ROUTES

1. Director — State what changes for the viewer. Plan around that change. Protect the inherited pose, screen direction, landmark, sound and next cue at every join. Start with the hardest contact. Keep all departments on one cut and clock. Change distance only when there is new information.
2. Asset Manager — Verify the requested look and its provenance against an existing imported model with actual companions. Check identity, variant, permissions, rig type, attachment and material evidence separately. Hold unresolved substitutions. Compare reference and candidate at matched angle, scale and lighting.
3. World Builder — Plan from a street-level route and overhead landmarks. Preserve sightlines, human scale, distinct foreground and distant layers, interior access and continuity of damage. Give residents jobs, individual attention and evacuation routes. Research and assembly are separate assignments.
4. Animator — Stage desire, effort and consequence. For rigid R6 keep block limbs, flat ends, whole-face swaps and a still mouth. Express weight through stance, pelvis, torso angle and shoulder rotation. Preserve the real rig for other bodies. Use support changes and timing to show personality. Maintain individual trajectories through cuts.
5. Lighting — Stage on clean picture. Keep faces and clothing legible through cast shadow and bright effects. Compare a matched first frame, peak, release and response. Check the camera move and the darkest view. Use soft edges once before typography. Treat lighting as part of the action.
6. Audio — Protect narration, intelligibility, voice identity, pauses and captions. Match specific events on the master timeline. Give a cue direction, a distinct attack, physical body and a decaying tail. Let music use natural openings. Listen to the actual decoded export in stereo and mono. Track source rights.
7. Reviewer methods — Compare the intended read with evidence at normal speed, then isolate the first bad frame. Log the issue, its consequence, smallest correction and recheck. No automatic grading or approval. The former Reviewer is stopped. The owner reviews Three Earths.

"""+read(ref/'Decisions.md')+"""

CHARACTER INTAKE

"""+unlinks(read(im/'SKILL.md').split('---',2)[2])+"""

BODY MECHANICS AND ACTING

"""+unlinks(read(hm/'SKILL.md').split('---',2)[2])+"""

"""+unlinks(read(hm/'references/mechanics.md'))+"""

"""+read(hm/'references/lessons.md')+"""

REAL EXAMPLES AND BOUNDARIES

"""+read(im/'references/cases.md')+"""

"""+read(ref/'Studies/Continuity.md')+"""

"""+read(ref/'Studies/Recovered decisions.md')+"""

TOOL USE

The full ZIP includes a read-only source-bundle checker, a Blender collection check, a world-space motion sampler and a configurable motion audit. Use measured tracks and rig-specific limits. If working from images only, describe visible faults, infer causes cautiously and state what is unverified. If writing prompts only, give stable landmarks, ordered actions, times, explicit support and release, a visible consequence and an end pose. Never claim playback or tool use without evidence.

The source record comprises three Chester Sampson lessons studied via timed captions, the five Import Chara exchanges and saved handoffs, all seven role memories, project notes, archive manifests and selected decisions from 23 recovered chat groups. This is a reusable synthesis. The private library, project files, licenses and native media remain with the owner."""
write(brief,summary.replace('**',''))
explain="""ROBLOX PRODUCTION ARCHIVE  /  01
Use the knowledge without recreating the old sessions.

FASTEST HANDOFF
Attach this ZIP and describe the shot or task. If a chat cannot unpack files, send Roblox Crew - AI brief.txt alone. For an assistant with a short context window, send the relevant SKILL.md plus the one role or example needed. A video generator that only accepts prompt text should receive a shot prompt prepared by the planning assistant.

Suggested message
"""+request+"""

STARTING POINTS
• roblox-production-archive/SKILL.md routes crew decisions and earlier work. Its references/Decisions.md resolves important conflicts. Open references/Departments for role records, references/Studies for examples, references/Toolkit for tools, and references/Archives.md for provenance.
• import-chara/SKILL.md handles native appearance, layered clothing, variants and packed Blender handoffs. Use references/inspection.md and references/obj.md for commands.
• humanoid-motion/SKILL.md covers weight, contact, reach, acting and graph polish. Its examples include a moving deck and a configurable Blender marker map.

A skill-aware assistant can discover each of the three folders in its skills directory. Preserve each folder as a unit. No installers or activation scripts are needed. Keep local copies of your existing instructions. Read the current brief first. Loading knowledge does not create sessions or train a model.

READ-ONLY CHECKS
From this extracted folder, use Python 3.9+ for the following commands.
  python -B roblox-production-archive/scripts/recall.py --verify
  python -B roblox-production-archive/scripts/recall.py "contact" --scope Animator
  python -B import-chara/scripts/test_obj.py
  python -B humanoid-motion/scripts/test_motion.py

The verifier covers the archive skill. SHA256SUMS.txt covers the whole distribution except itself. Some additional tools need Blender, FFmpeg, Node or local production inputs. No plug-ins, third-party runtimes or project assets are included. Inspect prerequisites before use. Use trusted copies, separate destinations and only the tools needed for the current request.

SCOPE
This is an archive of working knowledge and reusable tools, not a media or account backup. It preserves seven department records with private link targets removed and eight supporting skill guides adapted as reference material. The crew library's private chats, full historical scripts, media, user identifiers and external asset collections stay local. The old Reviewer role is reference-only. The owner took over review of Three Earths. No delegation, approval, publication or rights transfer is implied.

The inventory represents 72 workspace containers plus two private recovery packs, including one byte-identical duplicate of Aerial Combat. Its portable file names are abbreviated where needed. 71 ZIP containers passed CRC checks. Two TAR.GZ files and one RAR were listed. All containers were fingerprinted. No historical production was rerendered for this archive. Earlier reports describe their own inspections. Three linked sessions lack saved dialogue.

The separate local source shelf and member CSV belong to the owner and are not required to read this package."""
bundle={'START HERE.txt':explain.encode(),'Roblox Crew - AI brief.txt':brief.read_bytes(),'Send this.txt':(request+'\n\nMy brief:\n').encode()}
for skill in (master,im,hm):
    for k,v in extract(skill).items():
        name=skill.name+'/'+k
        s=v.decode('utf-8-sig')
        assert not re.search(r'(?i)codex://|[A-Z]:[\\/]Users[\\/]|3142718223|01a27e9d|janss|\.ROBLOSECURITY|BEGIN PRIVATE KEY',s),name
        if k.endswith('.py'):ast.parse(s)
        if k.endswith('.json'):json.loads(s)
        if k.endswith('.md'):
            for link in re.findall(r'\]\((?!https?://|#)([^)\n]+)\)',s):
                dst=(skill/k).parent/unquote(link.split('#')[0])
                assert dst.is_file(),(k,link)
        bundle[name]=v
bundle['SHA256SUMS.txt']=''.join(f'{sha(b)}  {name}\n' for name,b in sorted(bundle.items())).encode()
with zipfile.ZipFile(here,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for k,v in bundle.items():z.writestr(k,v)
with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(here) as z:
    root=Path(tmp)
    assert z.testzip() is None
    assert len(z.namelist())==len(set(x.casefold() for x in bundle))
    for n in z.namelist():
        assert (root/n).resolve().is_relative_to(root.resolve())
    z.extractall(root)
    for line in read(root/'SHA256SUMS.txt').splitlines():
        h,q=line.split('  ',1)
        assert sha((root/q).read_bytes())==h
    def run(*args):
        proc=subprocess.run(list(args),cwd=root,encoding='utf-8',capture_output=True)
        if proc.returncode:raise RuntimeError((proc.stdout,proc.stderr))
        return proc.stdout+proc.stderr
    py=[sys.executable,'-B','-X','utf8']
    find=py+['roblox-production-archive/scripts/recall.py']
    print(run(*find,'--verify'))
    for who in roles:
        assert '/'+who+'/Memory.md' in run(*find,'department','--scope','Departments/'+who+'/Memory.md'),who
    assert 'Flashpoint' in run(*find,'Flashpoint','--scope','Studies')
    tool='roblox-production-archive/references/Toolkit/'
    for name in ['import-chara/scripts/test_obj.py','humanoid-motion/scripts/test_motion.py',tool+'world-builder/scripts/test_board.py']:
        print(name,run(*py,name).strip().splitlines()[-3:])
    print(run('node','--test',tool+'r6-film-director/scripts/call-sheet.test.mjs')[-185:])
    print(run('node',tool+'roblox-animation-direction/scripts/exposure_sheet.mjs',tool+'roblox-animation-direction/assets/gate.json','--step','2','--keep','26-31,39')[:125])
    assert 'within limits' in run(*py,'humanoid-motion/scripts/check_motion.py','humanoid-motion/examples/platform.json')
    print('Skill links, hashes, syntax, example, all seven role searches and tests passed.')
print('Tools including tests',Counter(Path(k).suffix for k in bundle))
print(len(bundle),'files,',here.stat().st_size,'ZIP bytes,',len(read(brief).split()),'brief words, longest path', max(map(len,bundle)))
print('ZIP SHA',sha(here.read_bytes()))
