import React, {useMemo} from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {F} from '../lib/fonts';
import {beats, length, voiceStart} from '../lib/timeline';
import {inOut, keys, mix, p, rand} from '../lib/anim';
import {Bed, Captions, Sfx, Voice} from '../lib/ui';
import {JetSide} from '../lib/jet';

const ID = 'c1-microburst-storm';
const GLOW = '#FFC98A', COOL = '#A9D4FF', RED = '#FF6A55';
const GROUND = 1290; // y of the ground line on screen
const frag = `
varying vec2 vUv; uniform float t,flash,flashX,burst,cx;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;mat2 m=mat2(1.6,1.2,-1.2,1.6);for(int i=0;i<6;i++){s+=a*n(p);p=m*p;a*=.5;}return s;}
void main(){
  vec2 u=vUv; float g=.328; float y=(u.y-g)/(1.-g); vec2 q=vec2(u.x*.5625,u.y);
  // clear dusk behind the storm
  vec3 sky=mix(vec3(.98,.60,.34),vec3(.52,.42,.50),smoothstep(0.,.20,y)); sky=mix(sky,vec3(.14,.19,.30),smoothstep(.12,.55,y));
  sky*=.82+.22*exp(-pow((u.x-.92)*2.2,2.));
  // cloud mass with a ragged, rolling base
  vec2 w=vec2(fbm(q*3.2+vec2(t*.012,0.)),fbm(q*3.2+vec2(5.2,t*.016)));
  float f1=fbm(q*4.6+w*2.2+vec2(t*.02,-t*.006)), f2=fbm(q*11.+w*3.+7.);
  float base=.43+.10*(f1-.5)+.035*(f2-.5)-.055*exp(-pow((u.x-cx)/.23,2.));
  float c=smoothstep(base-.035,base+.055,y+.05*(f1-.5));
  float lum=pow(smoothstep(.25,.82,f1+.28*(f2-.5)),1.35);
  vec3 cloud=mix(vec3(.070,.088,.130),vec3(.50,.54,.64),lum*(.45+.65*y));
  float under=exp(-max(0.,y-base)*13.); cloud+=vec3(.55,.29,.15)*under*(.25+.9*f2)*(.4+.6*smoothstep(.2,1.,u.x));
  float bolt=flash*exp(-pow((u.x-flashX)*2.6,2.)-pow((y-.62)*2.4,2.)); cloud+=vec3(.72,.82,1.)*bolt*(.45+1.5*lum);
  vec3 col=mix(sky,cloud,c);
  // rain shaft: falls, hits the ground, spreads
  float d=(u.x-cx), spread=.10+.03*(1.-y)+burst*.15*exp(-y*9.);
  float shaft=smoothstep(spread*1.5,spread*.35,abs(d)+.02*(f2-.5))*smoothstep(base+.10,base-.02,y);
  float streak=n(vec2(u.x*150.+d*40.*(1.-y),u.y*7.+t*2.6))*.6+n(vec2(u.x*70.,u.y*3.+t*1.7))*.4;
  float dens=shaft*(.50+.42*streak)*(.35+.65*burst);
  col=mix(col,vec3(.42,.47,.56)+vec3(.35,.4,.5)*flash*.5,clamp(dens,0.,.93));
  // dust and spray rolling outwards along the ground
  float r=burst*.34; for(int k=0;k<2;k++){float s=k==0?-1.:1.; vec2 o=vec2(cx+s*r,.055); vec2 e=(vec2(u.x,y)-o)*vec2(1.,1.55); float a=atan(e.y,e.x*s); float len=length(e);
    float roll=smoothstep(.115,.02,len+.030*sin(a*3.-t*2.4)+.05*(fbm(e*18.+vec2(-t*.9*s,t*.4))-.5)); col=mix(col,vec3(.62,.55,.52)*(.75+.5*f2)+vec3(.5,.6,.8)*flash*.25,roll*.72*smoothstep(0.02,.35,burst));}
  float skirt=smoothstep(r+.03,r-.10,abs(d))*exp(-y*24.)*burst; col=mix(col,vec3(.60,.55,.54),skirt*.8);
  // wet ground
  if(u.y<g){float z=(g-u.y)/g; vec3 gr=mix(vec3(.17,.145,.15),vec3(.055,.062,.085),smoothstep(0.,.6,z)); float rf=n(vec2(u.x*46.,z*130.)); gr+=vec3(.62,.36,.2)*.5*exp(-z*4.)*rf*smoothstep(.1,1.,u.x); gr+=vec3(.6,.7,.9)*flash*.13*exp(-z*5.)*(.4+rf); col=gr;}
  gl_FragColor=vec4(pow(max(col,0.),vec3(.95)),1.);
}`;
const Shader: React.FC<{u: Record<string, number>}> = ({u}) => {
  const m = useMemo(() => new THREE.ShaderMaterial({uniforms: {t: {value: 0}, flash: {value: 0}, flashX: {value: 0.5}, burst: {value: 0}, cx: {value: 0.5}}, vertexShader: 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: frag, depthTest: false}), []);
  Object.entries(u).forEach(([k, v]) => { m.uniforms[k].value = v; });
  return <mesh material={m} frustumCulled={false}><planeGeometry args={[2, 2]} /></mesh>;
};
/** Wind at a point (in screen pixels): down in the core, out along the ground. */
const wind = (x: number, y: number) => {
  const X = (x - 540) / 210, h = Math.max(0, (GROUND - y) / 640), core = Math.exp(-X * X);
  const out = X * Math.exp(-(Math.abs(X) - 1) * 0.55 * (Math.abs(X) > 1 ? 1 : 0)) * Math.exp(-h * 4.2) * 1.5;
  return [out, core * Math.min(1, h * 2.6) * 1.25 - (Math.abs(X) > 1.7 ? Math.exp(-h * 3) * 0.16 : 0)];
};
const useTrails = () => useMemo(() => Array.from({length: 130}, (_, i) => {
  const pts: [number, number][] = []; let x = 540 + (rand(i) - 0.5) * 400, y = 640 + rand(i + 500) * 260;
  for (let k = 0; k < 110; k++) { pts.push([x, y]); const [a, b] = wind(x, y); x += a * 10; y += b * 10; if (y > GROUND - 8) y = GROUND - 8 - rand(i + k) * 3; }
  return {pts, off: rand(i + 900) * 110};
}), []);

export const C1Storm: React.FC = () => {
  const f = useCurrentFrame(), B = beats(ID), s = (i: number) => B[i].from, v = (i: number, t: number) => voiceStart(B[i]) + B[i].voice * t, end = length(ID);
  const trails = useTrails(), go = f >= s(5);
  const strikes: [number, number][] = [[3, 0.7], [Math.round(s(1) + 8), 0.35], [Math.round(v(3, 0.3)), 0.6], [Math.round(s(4) - 3), 0.3]];
  const flash = strikes.reduce((a, [k]) => a + (f >= k ? Math.exp(-(f - k) / 5) * (0.65 + 0.35 * Math.sin((f - k) * 2.4)) : 0), 0), fx = [...strikes].reverse().find(([k]) => f >= k)?.[1] ?? 0.5;
  const burst = go ? 1 : keys(f, [[0, 0.25], [s(1), 0.25], [v(1, 1), 1]]);
  // Flight path, right to left: headwind, core, tailwind. Then a second take that goes around instead.
  const t = keys(f, [[s(1), 0], [s(2), 0.12], [s(3), 0.42], [s(4), 0.66], [s(5) - 2, 1]], (q) => q);
  const X = go ? mix(1010, 760, p(f, s(5), end, (q) => q)) : mix(1080, 120, t);
  const Y = go ? keys(f, [[s(5), 985], [v(5, 0.42), 1030], [end, 700]], inOut) : keys(t, [[0, 930], [0.34, 985], [0.44, 1000], [0.68, 1165], [0.86, 1212], [1, 1240]], (q) => q);
  const pitch = go ? keys(f, [[s(5), -4], [v(5, 0.42), -3], [v(5, 0.62), 15], [end, 13]]) : keys(t, [[0, -4], [0.3, -2], [0.45, -7], [0.7, -10], [0.82, 6], [1, 8]]);
  const ias = go ? keys(f, [[s(5), 140], [s(5) + 12, 156], [v(5, 0.42), 158], [end, 172]]) : keys(f, [[0, 140], [6, 140], [v(0, 0.55), 160], [s(1), 161], [s(2), 160], [v(2, 0.6), 174], [s(3), 172], [s(4), 138], [v(4, 1), 96], [s(5), 92]]);
  const trend = go ? 1 : f < s(3) ? 1 : -1, warn = ias < 125, big = 1 - p(f, s(1) - 6, s(1) + 12, inOut);
  const cam = keys(f, [[0, 1.55], [s(1) - 4, 1.42], [s(1) + 26, 1], [s(5), 1], [end, 1.08]]);
  const shake = !go && t > 0.36 && t < 0.98 ? Math.sin(f * 1.9) * 5 + Math.sin(f * 3.1) * 3 : 0, vis = p(f, s(1) + 4, s(1) + 26);
  const Label: React.FC<{x: number; y: number; c: string; o: number; children: React.ReactNode; size?: number}> = ({x, y, c, o, children, size = 74}) => <text x={x} y={y} textAnchor="middle" direction="rtl" fontFamily="Frank Ruhl Libre" fontWeight={800} fontSize={size} fill={c} opacity={o} style={{paintOrder: 'stroke'}} stroke="rgba(6,9,16,.75)" strokeWidth={12} strokeLinejoin="round">{children}</text>;
  const Arr: React.FC<{x: number; y: number; dx: number; dy: number; c: string; o: number}> = ({x, y, dx, dy, c, o}) => { const L = Math.hypot(dx, dy), a = (Math.atan2(dy, dx) * 180) / Math.PI, k = 1 + 0.06 * Math.sin(f / 3); return <g transform={`translate(${x},${y}) rotate(${a}) scale(${k},1)`} opacity={o}><path d={`M0,-9 H${L - 44} V-32 L${L},0 L${L - 44},32 V9 H0 Z`} fill={c} stroke="rgba(6,9,16,.55)" strokeWidth={5} strokeLinejoin="round" /></g>; };
  return (
    <AbsoluteFill style={{background: '#0a0d14'}}>
      <AbsoluteFill style={{transform: `scale(${cam})`, transformOrigin: '50% 46%'}}>
        <div style={{width: 540, height: 960, transform: 'scale(2.004)', transformOrigin: '0 0', filter: big > 0 ? `blur(${big * 5}px)` : undefined}}>
          <ThreeCanvas width={540} height={960} orthographic><Shader u={{t: f / 30 + 40, flash: Math.min(1.3, flash), flashX: fx, burst, cx: 0.5}} /></ThreeCanvas>
        </div>
        <svg width={1080} height={1920} style={{position: 'absolute', opacity: 1 - big}}>
          {flash > 0.35 && f >= s(1) && <path d={(() => { let x = fx * 1080, d = `M${x},420`; for (let i = 1; i < 14; i++) { x += (rand(i + Math.round(fx * 90)) - 0.5) * 92; d += `L${x},${420 + i * 66}`; } return d; })()} fill="none" stroke="#EAF3FF" strokeWidth={7} opacity={Math.min(1, flash)} style={{filter: 'drop-shadow(0 0 16px #bcd8ff)'}} />}
          <g opacity={0.62 * p(f, v(1, 0.55), v(1, 1))}>{trails.map((q, i) => { const k = (f * 1.25 + q.off) % 110, a = Math.floor(k), seg = q.pts.slice(Math.max(0, a - 7), a + 1); if (seg.length < 2) return null; const fade = Math.min(1, k / 12) * Math.min(1, (110 - k) / 22); return <path key={i} d={'M' + seg.map((w) => w.map((z) => z.toFixed(1)).join(',')).join('L')} fill="none" stroke="#E9F2FF" strokeWidth={3.4} strokeLinecap="round" opacity={fade} />; })}</g>
          {/* runway and approach lights */}
          <rect x={-40} y={GROUND + 6} width={330} height={16} fill="#5b6270" />{Array.from({length: 7}, (_, i) => <circle key={i} cx={-20 + i * 48} cy={GROUND + 4} r={6} fill="#fff" />)}<rect x={282} y={GROUND - 4} width={9} height={18} fill="#39e08a" />
          {Array.from({length: 9}, (_, i) => { const on = (Math.floor(f / 2) + i) % 9 === 0; return <circle key={i} cx={340 + i * 84} cy={GROUND + 4} r={on ? 12 : 6} fill={on ? '#fff' : '#FFD9A6'} style={{filter: `drop-shadow(0 0 ${on ? 22 : 9}px #ffe3b8)`}} />; })}
          <line x1={250} y1={GROUND} x2={1140} y2={915} stroke="#fff" strokeWidth={4} strokeDasharray="20 18" opacity={0.6 * vis} />
          {go && <path d={`M1110,975 C1000,1050 930,1030 ${X + 150},${Y + 45}`} stroke="#7CF0B0" strokeWidth={8} fill="none" opacity={p(f, v(5, 0.6), v(5, 0.8))} strokeDasharray="26 16" />}
          <g opacity={f < s(1) ? 0 : 1} transform={`translate(${X},${Y + shake}) rotate(${pitch}) scale(${mix(0.3, 0.33, t)}) translate(-500,0)`}>
            <ellipse cx={-120} cy={26} rx={210} ry={48} fill="url(#beam)" /><JetSide body="#C9D2DF" shade="rgba(8,12,22,.6)" stripes={['#2B4C86']} fin="#2B4C86" wing="#8D99AB" engine="#A7B2C2" glass="#0E1626" windows="#FFE2A8" gear={!go || f < v(5, 0.62)} />
            <circle cx={985} cy={-12} r={Math.floor(f / 15) % 2 ? 20 : 0} fill="#fff" style={{filter: 'drop-shadow(0 0 40px #fff)'}} />
          </g>
          <defs><radialGradient id="beam" cx="1" cy=".5" r="1"><stop offset="0" stopColor="rgba(255,246,220,.95)" /><stop offset="1" stopColor="rgba(255,246,220,0)" /></radialGradient></defs>
          {(() => { const o1 = p(f, s(2) + 2, s(2) + 12) * (1 - p(f, s(3) - 6, s(3) + 2)), o2 = p(f, s(3) + 2, s(3) + 12) * (1 - p(f, s(4) - 6, s(4) + 2)), o3 = p(f, s(4) + 2, s(4) + 12) * (1 - p(f, s(5) - 6, s(5))); return (<>
            <Arr x={560} y={860} dx={270} dy={0} c={COOL} o={o1} /><Label x={700} y={800} c={COOL} o={o1}>רוח אף</Label>
            {[440, 540, 640].map((x, i) => <Arr key={x} x={x} y={700 + (i === 1 ? 24 : 0)} dx={0} dy={230} c="#fff" o={o2} />)}<Label x={540} y={660} c="#fff" o={o2} size={66}><tspan>6,000 רגל לדקה</tspan></Label>
            <Arr x={640} y={1010} dx={-280} dy={0} c={RED} o={o3} /><Label x={500} y={950} c={RED} o={o3}>רוח גב</Label>
          </>); })()}
        </svg>
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(5,8,14,.5), rgba(5,8,14,0) 30%, rgba(5,8,14,0) 64%, rgba(5,8,14,.5) 82%)'}} />
      {/* airspeed */}
      <div style={{position: 'absolute', top: mix(196, 520, big), left: 0, width: 1080, display: 'flex', justifyContent: 'center', transform: `scale(${mix(0.62, 1, big)})`, transformOrigin: '50% 0'}}>
        <div dir="ltr" style={{display: 'flex', alignItems: 'center', gap: 26, fontFamily: F.dial, color: warn ? RED : '#fff', background: 'rgba(6,9,16,.72)', border: `6px solid ${warn ? RED : 'rgba(255,255,255,.85)'}`, borderRadius: 18, padding: '18px 44px 22px'}}>
          <svg width={70} height={250} style={{transform: trend < 0 ? 'scaleY(-1)' : undefined}}><path d="M35,245 V40" stroke={trend > 0 ? '#7CF0B0' : RED} strokeWidth={16} /><path d="M35,2 L68,58 H2 Z" fill={trend > 0 ? '#7CF0B0' : RED} /></svg>
          <div style={{fontWeight: 700, fontSize: 300, lineHeight: 1, fontVariantNumeric: 'tabular-nums', width: 610, textAlign: 'center'}}>{Math.round(ias)}</div>
          <div style={{fontSize: 52, fontWeight: 700, opacity: 0.85, lineHeight: 1.2}}>IAS<br />KT</div>
        </div>
      </div>
      {!go && f >= s(4) && <div dir="ltr" style={{position: 'absolute', top: 452, width: '100%', textAlign: 'center', fontFamily: F.dial, fontWeight: 700, fontSize: 76, letterSpacing: 6, color: '#fff', opacity: Math.floor(f / 8) % 2 ? 1 : 0.3}}><span style={{background: '#D4281B', padding: '6px 34px'}}>WINDSHEAR</span></div>}
      {go && <div dir="ltr" style={{position: 'absolute', top: 452, width: '100%', textAlign: 'center', fontFamily: F.dial, fontWeight: 700, fontSize: 70, letterSpacing: 5, color: '#0B1E14', opacity: p(f, v(5, 0.6), v(5, 0.7))}}><span style={{background: '#7CF0B0', padding: '6px 34px'}}>GO AROUND</span></div>}
      <Captions id={ID} style={{top: 1378, fontFamily: F.frank, fontWeight: 800, fontSize: 80, lineHeight: 1.14, color: '#fff', textShadow: '0 3px 20px rgba(0,0,0,.85)'}} hot={{color: GLOW}} />
      <AbsoluteFill style={{background: '#EAF2FF', opacity: Math.min(0.32, flash * 0.24)}} />
      <Voice id={ID} />
      <Bed s="bed_rain" id={ID} v={0.16} /><Bed s="bed_wind" id={ID} v={0.2} from={s(1)} /><Bed s="pad_dark" id={ID} v={0.3} /><Bed s="bed_jet" id={ID} v={0.1} from={s(1)} />
      <Sfx at={3} s="thunder" v={0.5} /><Sfx at={s(1) + 10} s="thunder" v={0.42} rate={0.85} /><Sfx at={v(3, 0.3)} s="thunder" v={0.5} /><Sfx at={v(0, 0.2)} s="blip" v={0.35} /><Sfx at={v(0, 0.5)} s="blip" v={0.35} rate={1.3} />
      <Sfx at={s(1) - 6} s="whoosh_low" v={0.55} /><Sfx at={s(2)} s="riser" v={0.22} /><Sfx at={s(3)} s="whoosh_down" v={0.6} /><Sfx at={s(4) + 4} s="caution" v={0.2} /><Sfx at={v(4, 0.7)} s="caution" v={0.2} />
      <Sfx at={s(5) - 5} s="whoosh" v={0.45} /><Sfx at={v(5, 0.55)} s="riser" v={0.4} /><Sfx at={v(5, 0.98)} s="chime" v={0.3} />
    </AbsoluteFill>
  );
};
