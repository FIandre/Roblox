"""Short local selects, in story order. Fade only the cut ends of the sound."""
from release import *
output=ROOT/'Flashpoint 10 - Face highlights.mp4'
windows=[(27.75,2.5),(58,2.5),(77.5,8)]
inputs=['-threads','6','-i',OUT]
parts=['[0:v]split=3[vin0][vin1][vin2]', '[0:a]asplit=3[ain0][ain1][ain2]']
for j,(start,d) in enumerate(windows):
    parts+=[f'[vin{j}]trim=start={start}:duration={d},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos[v{j}]',
            f'[ain{j}]atrim=start_sample={int(start*48000)}:end_sample={int((d+start)*48000)},asetpts=PTS-STARTPTS,afade=t=in:d=0.022,afade=t=out:st={d-.045}:d=0.044[a{j}]']
parts+=["[v0][v1][v2]concat=n=3:v=1:a=0,settb=1/120,setpts='if(lt(N,120),N*5,600+(N-120)*4)'[v]",
        '[a0][a1][a2]concat=n=3:v=0:a=1,asetpts=N/SR/TB[a]']
sp.run([*FF,'-v','error',*inputs,'-filter_complex_threads','5','-filter_complex',';'.join(parts),
    '-map','[v]','-map','[a]','-fps_mode','passthrough','-enc_time_base:v','1:120','-video_track_timescale','12000',
    '-c:v','libx264','-threads:v','8','-preset','veryfast','-crf','15','-bf','0','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
    '-c:a','aac','-b:a','224k','-movflags','+faststart',output],check=True)
v=sp.check_output([*FF,'-v','error','-i',output,'-an','-vf','scale=90:160','-pix_fmt','gray','-enc_time_base:v','1:120','-fps_mode','passthrough','-f','rawvideo','-'])
frames=np.frombuffer(v,np.uint8).reshape(-1,160,90)
def aud(file):
    return np.frombuffer(sp.check_output([*FF,'-v','error','-i',file,'-vn','-ac','1','-ar','48000','-f','f32le','-']),np.float32)
full=aud(OUT)
small=aud(output)
assert len(frames)==5*24+8*30,len(frames)
assert 13*48000<=len(small)<13*48000+1024,len(small)
cursor=0
from scipy.signal import correlate
for s,d in windows:
    X=full[int((s+.2)*48000):int((s+d-.2)*48000)]
    Y=small[int(cursor*48000):int((cursor+d)*48000)]
    lag=np.argmax(correlate(Y,X,mode='valid'))-9600
    print(s,lag)
    assert abs(lag)<=1,lag
    cursor+=d
print(len(frames),len(small),output.stat().st_size)
