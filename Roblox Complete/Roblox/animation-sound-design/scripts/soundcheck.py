"""Read-only dialogue and print checks. Python 3.10+ and FFmpeg, no packages."""
from pathlib import Path
from array import array
from fractions import Fraction
import argparse, subprocess, sys, json, re, math, os, shutil

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('print_file',type=Path,help='Stereo WAV or finished video with a stereo first audio stream')
    ap.add_argument('--ffmpeg',default=os.environ.get('FFMPEG') or shutil.which('ffmpeg'))
    ap.add_argument('--voice',type=Path,help='Aligned unity-gain mono voice stem')
    ap.add_argument('--srt',type=Path,help='Subtitles on the delivery clock')
    ap.add_argument('--fps',type=Fraction,help='e.g. 138/5')
    ap.add_argument('--frames',type=int)
    ap.add_argument('--json',type=Path,help='New output file, refuses overwrite')
    args=ap.parse_args()
    if not args.ffmpeg:
        fallback=Path('Campus Animation/_Work/voice_clone/bin/ffmpeg.exe')
        if not fallback.is_file():ap.error('Supply --ffmpeg or set FFMPEG.')
        args.ffmpeg=str(fallback.resolve())
    if bool(args.srt)!=bool(args.voice):ap.error('Supply --srt and --voice together.')
    if (args.fps is None)!=(args.frames is None) or (args.fps is not None and min(args.frames,args.fps)<=0):
        ap.error('Supply positive --frames and --fps together.')
    def ff(path,options):
        return subprocess.run([args.ffmpeg,'-nostdin','-nostats','-hide_banner','-xerror','-i',str(path),
            '-map','0:a:0','-vn',*options],capture_output=True,check=True)
    report=ff(args.print_file,['-af','ebur128=peak=true:framelog=verbose','-f','null','-']).stderr.decode(errors='replace').split('Summary:')[-1]
    def number(label):
        m=re.search(label+r':\s*(-?(?:[\d.]+|inf))',report)
        if not m:raise ValueError('Missing FFmpeg result for '+label)
        x=float(m[1]);return x if math.isfinite(x) else None
    result=dict(file=args.print_file.name,LUFS=number('I'),dBTP=number('Peak'),LRA=number('LRA'))
    rate=48000
    result['analysis_rate_hz']=rate
    def samples(path,stereo=False):
        opt=(['-af','pan=mono|c0=0.5*c0+0.5*c1'] if stereo else ['-ac','1'])
        buf=array('f',ff(path,[*opt,'-ar',str(rate),'-f','f32le','-']).stdout)
        if sys.byteorder!='little':buf.byteswap()
        if not buf:raise ValueError('Empty audio')
        return buf
    def db(power):return round(10*math.log10(max(power,1e-14)),2)
    x=samples(args.print_file,True)
    result['decoded_seconds']=round(len(x)/rate,5)
    result['last_50_ms_mono_peak_dBFS']=db(max(abs(v) for v in x[-rate//20:])**2)
    if args.fps:
        result['decoded_minus_picture_ms']=round(1000*(len(x)/rate-float(args.frames/args.fps)),3)
    if args.voice:
        v=samples(args.voice)
        if abs(len(v)-len(x))>rate*.08:ap.error('Voice and print duration differ by over 80 ms. Check the conform.')
        def stamp(h,m,sec,ms):
            return (int(h)*3600+int(m)*60+int(sec))*rate+int(ms)*(rate//1000)
        rows=[]
        fmt=r'(\d+):(\d\d):(\d\d)[,.](\d{3})'
        raw=args.srt.read_text('utf-8-sig').strip()
        for block in re.split(r'\n[ \t]*\n',raw):
            lines=block.strip().splitlines()
            if len(lines)<3:raise ValueError('Invalid SRT block')
            m=re.match(fmt+r'\s*-->\s*'+fmt,lines[1])
            if not m:raise ValueError('Invalid SRT timestamp for '+lines[0])
            a,b=stamp(*m.groups()[:4]),stamp(*m.groups()[4:])
            if not 0<=a<b<=min(len(v),len(x))+rate//1000:raise ValueError('Cue outside audio '+lines[0])
            b=min(b,len(v),len(x))
            vv=sum(q*q for q in v[a:b])/(b-a)
            bg=sum((q-w)**2 for q,w in zip(x[a:b],v[a:b]))/(b-a)
            rows.append(dict(id=lines[0],start=a/rate,end=b/rate,voice_dbfs=db(vv),
                mono_residual_dbfs=db(bg),margin_db=10*math.log10(max(vv,1e-14)/max(bg,1e-14))))
        ranked=sorted(rows,key=lambda r:r['margin_db'])
        tied=[r['id'] for r in ranked if r['margin_db']-ranked[0]['margin_db']<=.1]
        for r in rows:r['margin_db']=round(r['margin_db'],3)
        result.update(cues=len(rows),within_0_1_db_of_lowest=tied,lowest_mono_margins=ranked[:6],
            caption_breaks_over_1s=[[a['end'],b['start']] for a,b in zip(rows,rows[1:]) if b['start']-a['end']>1],
            silent_voice_cues=[r['id'] for r in rows if r['voice_dbfs']<-65])
    data=json.dumps(result,indent=2,allow_nan=False)
    if args.json:
        with args.json.open('x',encoding='utf-8') as dst:dst.write(data+'\n')
    print(data)
if __name__=='__main__':main()
