"""Verify camera travel, roof framing, the sphere and the decoded transition."""
from release import *
from math import atan2, hypot, tan, radians
D=json.loads((FRAMES/'motion.json').read_text())
def at(n):
    return D[str(n)]
def cam(n):
    return at(n)['cam']
def distance(n):
    x,_,z=cam(n)[:3]
    return hypot(x,z)
def roof(n):
    x,y,z,tx,ty,tz,lens,roll=cam(n)
    radius=hypot(x-tx,z-tz)
    return .5+.5*tan(atan2(y-.056,radius)-atan2(y-ty,radius))/tan(radians(lens*.5))
travel=[distance(n) for n in range(207,292)]
assert min(np.diff(travel))>0
assert min(cam(f)[1] for f in range(576,610))>0
bottom=max(map(roof,range(576,604)))
assert bottom<.72
assert not any(t in (SRC/file).read_text() for t in ['summonCore','sealCore'] for file in ['story.js','plasma.js'])
shell=np.array([at(f)['impact'] for f in range(1536,1626)])
assert (shell[:,:3]==[-12,162,134]).all()
assert np.all(np.diff(shell[:,3])>0)
zoom=[at(f).get('recoil',{}).get('zoom',1) for f in range(1506,1790)]
assert min(zoom)==.5 and max(zoom)==1
assert all(at(f).get('negative')==1 and 'impact' not in at(f) for f in range(1632,1644))
assert at(1644).get('negative') is None
report=dict(retreat_m=[travel[0],travel[-1]],min_move_m_per_frame=min(np.diff(travel)),
            min_beam_camera_m=min(cam(f)[1] for f in range(576,610)),
            beam_origin_lowest_fraction=bottom,centre_xyz=shell[0,:3].tolist(),
            radius_m=[shell[0,3],shell[24,3],shell[-1,3]],zoom_min=min(zoom),
            widest_frames=[f+1506 for f,z in enumerate(zoom) if z==min(zoom)],
            negative_frames=[1632,1643],first_afterglow_frame=1644)
assert len(D)==2406
# Verify timing against the focal length and the world coordinates of the camera.
zooms=[tan(radians(30.5))/tan(radians(cam(i)[6]/2)) for i in (207,260,312,359)]
assert abs(zooms[0]-.8)<1.e-6 and .4<zooms[1]<.8 and abs(zooms[-1]-.7)<.002
climb=np.diff([cam(i)[1] for i in range(291,338)])
assert np.all(climb>0) and abs(tan(radians(30.5))/tan(radians(cam(360)[6]/2))-.7)<1e-7
assert all(at(i).get('arms')=={'right':[1,False],'left':[.763,True]} for i in range(1951,2394))
assert all('arms' not in at(i) for i in range(1951))
assert at(1716)['plume']==[1,1] and at(1865)['plume']==[.24,.38]
assert all('plume' not in at(i) for i in range(1866,1951))
pulses=[1538,1671,1701,1720,1761,1783]
assert at(1538)['recoil']['zoom']==.978 and at(1538)['samples']==11
assert all(at(i)['recoil']['zoom']<.9 and at(i)['samples']>=5 for i in pulses[1:])
report.update(zoom_street=zooms,rise_begins=291,climb_first_peak_m_per_s=[climb[0]*24,max(climb)*24],
       rooftop_first_frame=360,reveal_frames=443,arm_checks=at(2024)['arms'],plume_full_frame=1716,
       new_recoil_minima={i:at(i)['recoil']['zoom'] for i in pulses})
assert at(1560)['source']==1608 and at(1595)['source']<1734
assert at(1659)['source']==1797 and at(1668)['source']==1865
assert at(1646)['recoil']['zoom']==.5
report.update(impact_seconds=3,transition_frames=9,whirlpool_s=68.4)
# Match the actual source frame, not just a timestamp in a list of cues.
old=ROOT.parent/'Flashpoint 04'/'Build/renders/print'
def retained(n):
    return (FRAMES/f'{n:04d}.jpg').read_bytes()==(old/f'{n+48:04d}.jpg').read_bytes()
assert at(206)['source']==240 and at(213)['source']==247
assert at(662)['source']==720 and at(667)['source']==725 and at(704)['source']==752
# The artwork changes on the roof. Verify the exact framing across the join.
prior=json.loads((ROOT.parent/'Flashpoint 09/Build/renders/print/motion.json').read_bytes())
for n in [*range(610,614),*range(705,810)]:
 prior[str(n)].setdefault('source',n if n<=613 else n+48)
assert all(at(i)==prior[str(i)] for i in range(COUNT))
assert np.all(np.diff([613]+[at(i)['source'] for i in range(614,662)]+[720])>.99)
assert all(retained(i) for i in range(1626,1686))
def z(f):return at(f).get('recoil',{}).get('zoom',1.)
hits=[i for i in range(1506,1626) if z(i-1)>z(i)<z(i+1)]
assert hits==[1538] and abs(z(1538)-.978)<1e-7
assert all(z(f+1)>=z(f) for f in range(1538,1625))
report.update(underpass_s=206/24,versus_s=213/24,street_source_frame=247,
              sky_start=25,arrival_s=662/24,descent_frames=62,only_first_recoil=hits,
              retained_star_source_frames=60)
print(report,flush=True)
if '--camera' in sys.argv: sys.exit()
for film in (OUT,ROOT/'Flashpoint 10 - Phone.mp4'):
    frames=sp.check_output([*FF,'-v','error','-ss','67','-i',film,'-an','-frames:v','19',
          '-vf','scale=180:320:flags=area','-pix_fmt','rgb24','-enc_time_base:v','1:120','-fps_mode','passthrough','-f','rawvideo','-'])
    arr=np.frombuffer(frames,np.uint8).reshape(19,320,180,3)
    assert arr[:6].min()>=248,arr[:6].min()
    vals=arr[6:18].mean((1,2))
    assert np.all(vals[:,1]>vals[:,0]+23) and np.all(vals[:,1]>vals[:,2]+40),vals
    assert np.all(arr[6:18,120:205,60:120].max(3).min((1,2))<50)
    assert arr[18,:,:,2].mean()>arr[18,:,:,1].mean()
    report[film.name]=dict(first_live_frame_rgb=vals[0].round(1).tolist(),star_darkest_pixel=int(arr[6,120:205,60:120].max(2).min()))
    print(film.name,'white, inversion, afterglow passed')
(ROOT/'Build'/'Shot checks.json').write_text(json.dumps(report,indent=2))

