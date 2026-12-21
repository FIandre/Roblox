// The Butterfly Effect · portrait finishing pass, Three.js r170.
// Linear scene light → quarter-resolution highlights → selective focus, film grade → sRGB.
// All resources persist across frames. No history buffers or render-order dependencies.
const vertex=`
varying vec2 filmUV;
void main(){
  filmUV=position.xy*.5+.5;
  gl_Position=vec4(position.xy,0.,1.);
}
`;
const isolate=`
varying vec2 filmUV;
uniform sampler2D sourceTex;
uniform vec2 pixel;
uniform float night;
vec3 isolate(vec2 q){
  vec3 c=max(texture2D(sourceTex,q).rgb,vec3(0.));
  float peak=max(c.r,max(c.g,c.b));
  float knee=mix(.905,.655,night);
  float amount=smoothstep(knee-.18,knee+.37,peak);
  float gain=clamp((peak-knee+.18)/max(peak,.001),0.,1.);
  return c*(gain*amount*min(1.,3.6/max(.001,peak)));
}
void main(){
  vec2 d=pixel*vec2(1.,-1.);
  vec3 hot=isolate(filmUV+pixel)+isolate(filmUV-pixel)+isolate(filmUV+d)+isolate(filmUV-d);
  gl_FragColor=vec4(hot*.25,1.);
}`;
const bloomBlur=`
varying vec2 filmUV;
uniform sampler2D lightTex;
uniform vec2 axis;
void main(){
  vec3 b=.19648255*texture2D(lightTex,filmUV).rgb;
  vec2 u=axis*1.4117647;
  b+=.29690696*(texture2D(lightTex,filmUV+u).rgb+texture2D(lightTex,filmUV-u).rgb);
  u=axis*3.2941176;
  b+=.09447040*(texture2D(lightTex,filmUV+u).rgb+texture2D(lightTex,filmUV-u).rgb);
  u=axis*5.1764706;
  b+=.01038136*(texture2D(lightTex,filmUV+u).rgb+texture2D(lightTex,filmUV-u).rgb);
  gl_FragColor=vec4(b,1.);
}`;
const composite=`
varying vec2 filmUV;
uniform sampler2D sourceTex;
uniform highp sampler2D distances;
uniform sampler2D lightTex;
uniform float night;
uniform vec2 focusTerms;
uniform vec2 pixel;
uniform float time;
uniform vec4 lens;
uniform vec3 grade;
const vec3 weights=vec3(.2126,.7152,.0722);
float filmLuma(vec3 c){return dot(weights,c);}
float inverseRange(vec2 q){
  // Ratio of focus distance to axial distance. Use 1-depth for stable far detail.
  float z=texture2D(distances,q).x;
  return focusTerms.x+(1.-z)*focusTerms.y;
}
vec3 focusPass(vec2 uv,float edge){
  vec3 core=texture2D(sourceTex,uv).rgb;
  if(lens.x<.0001)return core;
  float ratio=inverseRange(uv);
  // The focus band extends from .77 to 1.23 times the aim distance.
  float background=clamp(1.-ratio*1.23,0.,1.);
  float foreground=clamp((ratio-1.298701)*.70,0.,.78);
  float disc=min(1.,lens.x*(max(background,foreground)+edge*.084));
  float texelRadius=disc*.0055/pixel.y;
  if(texelRadius<.43)return core;
  vec2 aperture=texelRadius*pixel;
  vec3 sum=core;
  float total=1.;
  // Vogel disc. Rotate a fixed spiral rather than jittering the aperture per frame.
  vec2 ray=vec2(.982,.189);
  const mat2 turn=mat2(-.73736888,.67549029,-.67549029,-.73736888);
  for(int i=0;i<14;i++){
    float radius=sqrt((float(i)+.63)/14.);
    vec2 q=uv+ray*radius*aperture;
    float neighbor=inverseRange(q);
    vec3 c=texture2D(sourceTex,q).rgb;
    // Preserve a crisp near silhouette when the far plane is out of focus.
    float mask=1.-smoothstep(.036,.216,neighbor-ratio);
    float sparkle=1.+.51*smoothstep(.52,1.45,filmLuma(c));
    float weight=mask*sparkle;
    sum+=weight*c;total+=weight;
    ray=turn*ray;
  }
  return mix(core,sum/total,smoothstep(.43,1.24,texelRadius));
}
// Compare opposite pairs so that sloping pavements remain flat, but intersections
// at the base of feet, buttresses, steps and ledges receive soft contact shadows.
float cornerShadow(vec2 uv){
  float z=inverseRange(uv);
  if(z<.018)return 1.;
  vec2 scale=vec2(pixel.x/pixel.y,1.);
  vec2 ray=vec2(.982,.189);
  const mat2 turn=mat2(-.73736888,.67549029,-.67549029,-.73736888);
  float amt=0.;
  for(int i=0;i<10;i++){
    float r=(.0016+.00018*float(i*i))*clamp(sqrt(z),.37,1.43);
    float a=inverseRange(uv+ray*scale*r)/z-1.;
    float b=inverseRange(uv-ray*scale*r)/z-1.;
    float both=smoothstep(.22,1.65,(a+b)/r);
    float weight=1.-smoothstep(2.,14.,max(abs(a),abs(b))/r);
    amt+=both*weight;
    ray=turn*ray;
  }
  return 1.-min(.44,amt*.065);
}
vec3 colorGrade(vec3 c,float edge){
  c=max(c*grade.x,vec3(0.));
  float l=filmLuma(c);
  float shadows=1.-smoothstep(.016,.31,l);
  float light=smoothstep(.12,.72,l);
  // Keep a cool ink black and a warmer daylight shoulder, with skin preserved.
  vec3 high=mix(vec3(1.055,1.016,.946),vec3(.984,1.021,1.053),night);
  vec3 low=mix(vec3(.956,.998,1.066),vec3(.944,1.011,1.039),night);
  c*=mix(low,high,smoothstep(.045,.49,l));
  c*=mix(.835-.087*night,1.095,smoothstep(.029,.46,l));
  c+=vec3(.0010,.00155,.0035)*shadows;
  float y=filmLuma(c);
  float chroma=1.+grade.y*(.131-.047*light);
  c=mix(vec3(y),c,chroma);
  c*=1.-edge*lens.z;
  // A short film shoulder retains the lunar surface and bright edges of magic.
  vec3 shoulder=max(c-.77,vec3(0.));
  c=min(c,vec3(.77))+.23*(1.-exp(-shoulder/.23));
  return max(c,vec3(0.));
}
void main(){
  vec2 d=filmUV*2.-1.;
  float edge=smoothstep(.16,1.97,dot(d,d));
  vec3 c=focusPass(filmUV,edge);
  c*=mix(cornerShadow(filmUV),1.,smoothstep(.56,1.95,filmLuma(c)));
  vec3 halo=texture2D(lightTex,filmUV).rgb;
  // Add a small colored fringe in dark air without lifting a bright face or sky.
  c+=halo*lens.y*mix(.135,.225,night)*(1.-.76*smoothstep(.14,.82,filmLuma(c)));
  c=colorGrade(c,edge);
  gl_FragColor=vec4(c,1.);
  #include <colorspace_fragment>
  vec2 samplePoint=gl_FragCoord.xy+mod(floor(time*24.+.5),251.)*vec2(31.7,13.1);
  float grain=fract(52.9829189*fract(dot(samplePoint,vec2(.06711056,.00583715))))-.5;
  gl_FragColor.rgb=clamp(gl_FragColor.rgb+grain*lens.w,0.,1.);
}`;

export function makeLens(T,r,width,height){
  const w=width|0,h=height|0,qw=Math.ceil(w/4),qh=Math.ceil(h/4);
  const gl=r.getContext?.();
  // Use matched sample counts on the float and 24-bit depth attachments.
  let hdr=!!r.extensions?.has?.('EXT_color_buffer_float');
  let samples=Math.min(4,r.capabilities?.maxSamples??4);
  if(gl?.getInternalformatParameter){
    const supported=format=>Array.from(gl.getInternalformatParameter(gl.RENDERBUFFER,format,gl.SAMPLES)||[]);
    const depths=supported(gl.DEPTH_COMPONENT24);
    const choose=format=>supported(format).filter(n=>n<=samples&&depths.includes(n)).sort((x,y)=>y-x)[0]||0;
    const fp=hdr?choose(gl.RGBA16F):0;
    if(hdr&&fp>0)samples=fp;
    else {hdr=false;samples=choose(gl.RGBA8);}
  }
  const settings={type:hdr?T.HalfFloatType:T.UnsignedByteType,format:T.RGBAFormat,
    minFilter:T.LinearFilter,magFilter:T.LinearFilter,generateMipmaps:false,
    colorSpace:T.LinearSRGBColorSpace,stencilBuffer:false};
  const depth=new T.DepthTexture(w,h,T.UnsignedIntType);
  depth.minFilter=depth.magFilter=T.NearestFilter;
  const picture=new T.WebGLRenderTarget(w,h,{...settings,samples,depthBuffer:true,
    depthTexture:depth,resolveDepthBuffer:true});
  const quarter=()=>new T.WebGLRenderTarget(qw,qh,{...settings,depthBuffer:false});
  const glow=quarter(),scratch=quarter();
  picture.texture.name='Linear negative';glow.texture.name='Soft highlight';scratch.texture.name='Highlight horizontal';
  const U=value=>({value});
  const night=U(0),sourceTex=U(picture.texture),pixel=U(new T.Vector2(1/w,1/h)),
    focusTerms=U(new T.Vector2()),time=U(0),lens=U(new T.Vector4()),grade=U(new T.Vector3());
  const pass=(fragmentShader,uniforms)=>new T.ShaderMaterial({vertexShader:vertex,fragmentShader,
    uniforms,depthTest:false,depthWrite:false,blending:T.NoBlending,toneMapped:false});
  const mask=pass(isolate,{sourceTex,pixel,night});
  const horizontal=pass(bloomBlur,{axis:U(new T.Vector2(.0048*h/w,0)),lightTex:U(glow.texture)});
  const vertical=pass(bloomBlur,{axis:U(new T.Vector2(0,.0048)),lightTex:U(scratch.texture)});
  const finish=pass(composite,{sourceTex,distances:U(depth),pixel,night,time,lens,grade,focusTerms,lightTex:U(glow.texture)});
  const plane=new T.BufferGeometry();
  plane.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,3,-1,0,-1,3,0],3));
  const layer=new T.Scene(),eye=new T.OrthographicCamera(-1,1,1,-1,0,1);
  const screen=new T.Mesh(plane,mask);
  screen.frustumCulled=false;layer.add(screen);
  function show(material,target){
    screen.material=material;
    r.setRenderTarget(target);r.render(layer,eye);
  }
  let previous,weather;
  function shoot(scene,camera,t,focusDistance,opts={}){
    if(previous!==scene){
      previous=scene;
      weather=scene.getObjectByName?.('Night sky and full moon')?.material?.uniforms?.weather;
    }
    night.value=Math.min(1,Math.max(0,opts.night??weather?.value?.y??((t>=58&&t<155)?1:0)));
    time.value=t;
    const near=camera.near,far=camera.far;
    const focus=Number.isFinite(focusDistance)&&focusDistance>0?focusDistance:0;
    focusTerms.value.set(focus/far,focus*(1/near-1/far));
    lens.value.set(focus?(opts.dof??1):0,opts.bloom??1,opts.vignette??.23,opts.grain??.007);
    grade.value.set(opts.exposure??1,opts.saturation??1,0);
    const old=r.getRenderTarget();
    try {
      r.setRenderTarget(picture);r.render(scene,camera);
      show(mask,glow);show(horizontal,scratch);show(vertical,glow);
      show(finish,old);
    } finally {
      if(r.getRenderTarget()!==old)r.setRenderTarget(old);
    }
  }
  shoot.dispose=()=>{
    for(const obj of [picture,glow,scratch,mask,horizontal,vertical,finish,plane])obj.dispose();
  };
  shoot.samples=samples;shoot.hdr=hdr;
  return shoot;
}
