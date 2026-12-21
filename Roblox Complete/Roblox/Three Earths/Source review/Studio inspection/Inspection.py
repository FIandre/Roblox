from pathlib import Path
from html import escape
import json,hashlib
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parent
evidence=json.loads((p/'Rig evidence.json').read_bytes())
assert [a['id'] for a in evidence]==['4968472648','204539813','5010795072','3024385221','98118596919181']
assert [len(a['joints']) for a in evidence]==[0,0,0,2,15]
assert all(a['enabledScripts']==0 for a in evidence)
assert sum(a['disabledScripts'] for a in evidence)==54
names=['Reed Richards','Beast','Namor candidate','Ant-Man','Winter Soldier']
verdicts=['R6 morph','Tool','R6 morph','Incomplete R6','R15']
notes=['Two R6 Humanoids. The six body parts are anchored. There is no root part or Motor6D joint.','A small action figure inside a Tool. No Humanoid, root part or Motor6D joints.','Two R6 Humanoids. The body and head are in separate groups. No root part or Motor6D joints. The listing does not confirm the identity.','The Endgame model has all six body parts and a root. Only the root and neck connect. Both shoulders and both hips are missing.','The Humanoid specifies R15. The torso is split, and the arms and legs have elbow, wrist, knee and ankle joints.']
views=['front','side','back']
def tile(i,v):
 f=f'{i+1:02}-{v}.png'
 return f'<a class="pic" href="{f}" target="_blank"><img alt="{names[i]} {v}" src="{f}"><span>{v.title()}</span></a>'
def card(i,a):
 j=json.loads((p.parent/'Name search'/'Info'/(a['id']+'.json')).read_bytes())
 assert j['asset']['name']==a['name']
 description=escape(a['name'])+' · '+escape(j['creator']['name'])
 return f'''<article><header><div><b>{i+1:02}</b> {names[i]}</div><strong>{verdicts[i]}</strong></header>
 <div class="grid">{''.join(tile(i,v) for v in views)}</div>
 <div class="stats">{len(a['humanoids'])} Humanoid · {len(a['joints'])} Motor6D · {a['disabledScripts']} scripts disabled</div>
 <p>{notes[i]}</p><a class="source" href="https://create.roblox.com/store/asset/{a['id']}" target="_blank" rel="noopener">{description} &nbsp; ↗</a></article>'''
sheet="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Studio inspection · R6 results</title><style>
*{box-sizing:border-box}body{margin:0 auto;max-width:1400px;background:#101721;color:#f5f8fc;font:16px/1.45 "Segoe UI",Arial,sans-serif;padding:25px}h1{font-size:32px;line-height:1.15;letter-spacing:-.6px;margin:0 0 8px}p{margin:8px 0 14px;color:#cfdbeb}a{color:#90e5dc;text-decoration:none}a:hover{text-decoration:underline}main{display:grid;gap:18px}article{background:#1a2637;padding:18px 22px;border-radius:13px;border:1px solid #334154}header,nav{display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between;align-items:center;margin-bottom:12px}header{font-weight:600;font-size:22px}strong{color:#ffd293;font-size:16px}b{font-size:16px;color:#8be2d6;margin-right:8px}.grid{display:grid;gap:12px;grid-template-columns:repeat(3,minmax(0,1fr))}.pic{display:block;position:relative;background:#283447;border-radius:6px;overflow:hidden}.pic img{display:block;width:100%;height:auto}.pic span{position:absolute;left:7px;bottom:7px;background:#0f1c2ddd;border-radius:4px;padding:3px 9px;color:white;font-size:13px}.stats{color:#a2bed8;margin-top:12px;font-size:14px}.source{font-size:14px}footer{margin-top:20px;color:#b6c9df}#lineup{margin-top:18px}#lineup img{max-width:100%;display:block;margin:auto;border-radius:10px}nav{margin:20px 0;font-size:15px}nav a{margin-right:10px} @media(max-width:680px){body{padding:12px}header{font-size:18px}article{padding:12px}.grid{grid-template-columns:1fr}.pic span{font-size:11px}h1{font-size:26px}} </style>
<body><h1>Studio inspection &nbsp; / &nbsp; Five Roblox models</h1>
<p>None of the five imports contains a complete R6 character. Select a view for its original Studio screenshot. Close-ups use different camera distances.</p>
<nav><a href="#lineup">Compare original sizes ↓</a><a href="Rig%20evidence.json">Read the joint and body-part checks ↗</a><a href="../Name%20search/Results.html">Compare the store previews ↗</a></nav>
<main>"""+''.join(card(i,a) for i,a in enumerate(evidence))+"""</main><section id="lineup"><h2>Original sizes</h2><a href="Lineup.png"><img src="Lineup.png" alt="Reed, Beast, Namor candidate, Ant-Man and Winter Soldier at original scale"></a></section>
<footer>Captured in Edit mode on a new unpublished Baseplate. Whole models were moved for the views. The original sizes and poses are preserved. Ambient lighting and exposure were raised for visibility. All 54 embedded scripts were disabled. No playtest, rig conversion, animation or publishing.</footer></body></html>"""
(p/'Index.html').write_text(sheet,encoding='utf-8')
with sync_playwright() as b:
 browser=b.chromium.launch(executable_path='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless=True,args=['--disable-gpu'])
 tab=browser.new_page(viewport={'width':1150,'height':920})
 tab.goto((p/'Index.html').as_uri())
 assert tab.locator("img").count()==16 and tab.evaluate('[...document.images].every(i=>i.complete&&i.naturalWidth===1215&&i.naturalHeight===935)')
 assert len({hashlib.sha256(f.read_bytes()).hexdigest() for f in p.glob('0?-*.png')})==15
 for w in [390,1150]:
  tab.set_viewport_size({'width':w,'height':900})
  assert tab.evaluate('document.documentElement.scrollWidth<=innerWidth')
 st=tab.add_style_tag(content='main{gap:7px}article{padding:6px 10px}header{margin:0 0 4px;font-size:17px}.stats,p,.source{display:none}.grid{gap:6px}strong{font-size:15px}')
 tab.locator('main').screenshot(path=str(p/'All views.jpg'),quality=94)
 st.evaluate('el=>el.remove()')
 tab.set_viewport_size({'width':1510,'height':820})
 tab.add_style_tag(content="""#lineup,footer,p,.stats,.source,nav,.pic span,.pic:not(:first-child){display:none}body{padding:20px 24px 24px}h1{font-size:24px;margin-bottom:18px}main{grid-template-columns:repeat(5,minmax(0,1fr));gap:12px}article{padding:0;display:flex;flex-direction:column}header{display:contents}.grid{grid-template-columns:1fr;order:1}.pic{border-radius:0}.pic img{height:340px;object-fit:cover}strong{order:2;padding:10px 12px 12px}header div{font-size:19px;padding:10px 12px 12px}""")
 tab.locator('body').screenshot(path=str(p/'Front views.png'))
 browser.close()
print('Verified 16 native Studio stills, five source records and two viewport sizes.')

