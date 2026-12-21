// Full-stream FFmpeg decode and phone-frame contact sheet. Refuses to overwrite files.
import {spawnSync} from 'node:child_process'
import {existsSync,statSync} from 'node:fs'
import {resolve,extname} from 'node:path'
const [source,output,marks,...other]=process.argv.slice(2)
const ffmpeg=process.env.FFMPEG||'ffmpeg'
function run(args) {
 const report=spawnSync(ffmpeg,['-nostdin','-hide_banner','-nostats','-n','-xerror',...args],{encoding:'utf8',windowsHide:true,maxBuffer:16*1024*1024})
 if(report.error)throw report.error
 if(report.status!==0)throw Error(report.stderr.slice(-1100))
 return report.stderr
}
try{
 if(!source||!output||!marks||other.length||!['.jpg','.jpeg'].includes(extname(output).toLowerCase())||output.includes('%'))throw Error('node scripts/review.mjs film.mp4 review.jpg "0.5,1.25,3"')
 if(!statSafe(source)||existsSync(output))throw Error('Use a local input file and a new JPG filename.')
 const times=marks.split(',').map(v=>v.trim()===''?NaN:Number(v))
 if(times.length>24||times.some((s,i)=>!Number.isFinite(s)||s<0||(i&&s<=times[i-1])))throw Error('Use 1 to 24 increasing times in seconds.')
 const log=run(['-i',resolve(source),'-map','0:v:0','-map','0:a:0?','-vf','scale=180:-2,blackdetect=d=0.4:pix_th=.03,freezedetect=n=-50dB:d=0.66','-af','volumedetect','-f','null','-'])
 const streams=log.split('Stream mapping:')[0], video=streams.split(/\r?\n/).find(row=>row.includes('Video:'))||''
 const fps=Number(video.match(/([\d.]+) fps/)?.[1]),frames=Number(log.match(/frame=\s*(\d+)/)?.[1])
 const dim=video.match(/ (\d+)x(\d+)(?:[ ,])/)
 if(!fps||!frames)throw Error('Cannot read frame rate or decoded frame total. Use a constant frame rate master.')
 const ids=times.map(t=>Math.round(t*fps))
 if(new Set(ids).size!==ids.length||ids.some(x=>x>=frames))throw Error('Choose distinct displayed frames inside the movie.')
 const cols=Math.min(ids.length,4),rows=Math.ceil(ids.length/cols)
 const filter="select='"+ids.map(n=>'eq(n,'+n+')').join('+')+"',scale=270:-2,tile="+cols+'x'+rows+':nb_frames='+ids.length+':padding=3:color=0x07131d'
 run(['-loglevel','error','-i',resolve(source),'-map','0:v:0','-an','-vf',filter,'-frames:v','1','-q:v','2',resolve(output)])
 if(!statSafe(output))throw Error('Contact sheet was not created.')
 const review=log.split(/\r?\n/).filter(x=>/black_start|freeze_start|freeze_duration|freeze_end|mean_volume:|max_volume:/.test(x)).map(x=>x.replace(/^.*?\] /,''))
 console.log(JSON.stringify({size:dim?dim[1]+'x'+dim[2]:'check manually',fps,decodedFrames:frames,approxSeconds:frames/fps,audio:streams.includes('Audio:'),times,zeroBasedFrames:ids,review},null,2))
}catch(e){console.error(e.message);process.exitCode=1}
function statSafe(file){return existsSync(file)&&statSync(file).isFile()&&statSync(file).size>0}
