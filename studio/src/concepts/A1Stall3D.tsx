import React, {useMemo} from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {F} from '../lib/fonts';
import {beats, length} from '../lib/timeline';
import {inOut, keys, mix, p, rand} from '../lib/anim';
import {Bed, Captions, Sfx, Voice} from '../lib/ui';
import {Arrow, Trainer} from '../lib/plane3d';

const ID = 'a1-stall-3d';
const YEL = '#FFD60A', RED = '#FF4B33';
const VS = 50; // knots, wings level
const vs = (deg: number) => VS / Math.sqrt(Math.cos((deg * Math.PI) / 180));

/** One function drives the 3D scene and the flat labels on top of it, so they can never drift apart. */
const state = (f: number) => {
  const B = beats(ID), s = (i: number) => B[i].from, last = s(6);
  const bank = f < last ? keys(f, [[s(1) - 4, 0], [s(1) + 30, 60]]) : keys(f, [[last, 28], [last + 26, 34], [last + 75, 56]]);
  const front = keys(f, [[s(2) - 6, 0], [s(2) + 22, 1]]);
  const back = keys(f, [[s(5) - 6, 0], [s(5) + 22, 1]]);
  const drift = Math.sin(f / 50) * 0.6;
  let pos: [number, number, number], look: [number, number, number] = [0, 0.4, 0], fov = 40;
  if (f < last) {
    const az = mix(mix(0.62 - f * 0.0016, 0, front), -0.5, back), d = mix(mix(32, 35, front), 31, back), h = mix(mix(4.2, 0.6, front), 5.5, back);
    pos = [Math.sin(az) * d + drift * 0.3, h, Math.cos(az) * d];
  } else {
    const t = p(f, last, last + 100, inOut);
    pos = [mix(-6, -3, t), mix(30, 27, t), mix(-40, -36, t)]; look = [mix(11, 13, t), -13, 16]; fov = 52;
  }
  return {bank, pos, look, fov, last, s};
};
const cam = (st: ReturnType<typeof state>) => {
  const c = new THREE.PerspectiveCamera(st.fov, 1080 / 1920, 0.1, 4000);
  c.position.set(...st.pos); c.lookAt(...st.look); c.updateMatrixWorld(); c.updateProjectionMatrix();
  return c;
};
const Cam: React.FC<{st: ReturnType<typeof state>}> = ({st}) => {
  const c = useThree((x) => x.camera) as THREE.PerspectiveCamera;
  c.fov = st.fov; c.near = 0.1; c.far = 4000; c.position.set(...st.pos); c.lookAt(...st.look); c.updateProjectionMatrix();
  return null;
};

const useGround = () => useMemo(() => {
  const S = 2048, cv = document.createElement('canvas'); cv.width = cv.height = S;
  const x = cv.getContext('2d')!; x.fillStyle = '#7E9A55'; x.fillRect(0, 0, S, S);
  const cols = ['#8FA85C', '#6F8F4D', '#A9B26A', '#C9B877', '#5F8148', '#B7A666', '#7F9F58', '#93A565', '#D4C68A'];
  let n = 1;
  const split = (a: number, b: number, w: number, h: number, d: number) => {
    n++;
    if (d === 0 || (d < 3 && rand(n) < 0.18)) {
      x.fillStyle = cols[Math.floor(rand(n + 9) * cols.length)]; x.fillRect(a, b, w, h);
      x.save(); x.beginPath(); x.rect(a, b, w, h); x.clip(); x.globalAlpha = 0.1; x.strokeStyle = '#3d4a22'; x.lineWidth = 2;
      const v = rand(n + 3) > 0.5; for (let k = 0; k < Math.max(w, h); k += 9) { x.beginPath(); v ? (x.moveTo(a + k, b), x.lineTo(a + k, b + h)) : (x.moveTo(a, b + k), x.lineTo(a + w, b + k)); x.stroke(); }
      x.restore(); x.strokeStyle = 'rgba(60,78,40,.55)'; x.lineWidth = 4; x.strokeRect(a, b, w, h);
      return;
    }
    const t = 0.34 + rand(n + 5) * 0.32;
    if (w > h) { split(a, b, w * t, h, d - 1); split(a + w * t, b, w * (1 - t), h, d - 1); } else { split(a, b, w, h * t, d - 1); split(a, b + h * t, w, h * (1 - t), d - 1); }
  };
  split(0, 0, S, S, 7);
  x.strokeStyle = '#D9D2BC'; x.lineWidth = 7; x.beginPath(); x.moveTo(0, S * 0.31); x.bezierCurveTo(S * 0.3, S * 0.4, S * 0.6, S * 0.2, S, S * 0.31); x.stroke();
  for (let i = 0; i < 900; i++) { const a = rand(i * 3) * S, b = rand(i * 3 + 1) * S; x.fillStyle = i % 2 ? '#456536' : '#54743F'; x.beginPath(); x.arc(a, b, 3 + rand(i) * 5, 0, 7); x.fill(); }
  const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(5, 5); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}, []);
const useRunway = () => useMemo(() => {
  const cv = document.createElement('canvas'); cv.width = 256; cv.height = 2048; const x = cv.getContext('2d')!;
  x.fillStyle = '#4A4E52'; x.fillRect(0, 0, 256, 2048); x.fillStyle = '#F4F4EF'; x.fillRect(10, 0, 5, 2048); x.fillRect(241, 0, 5, 2048);
  for (let i = 0; i < 8; i++) x.fillRect(30 + i * 26 - (i > 3 ? 0 : 6) + (i > 3 ? 8 : 0), 1900, 13, 110);
  for (let k = 300; k < 1650; k += 130) x.fillRect(124, k, 8, 74);
  x.save(); x.font = '900 130px Heebo'; x.textAlign = 'center'; x.fillText('26', 128, 1850); x.restore();
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}, []);
const usePuff = () => useMemo(() => {
  const cv = document.createElement('canvas'); cv.width = cv.height = 256; const x = cv.getContext('2d')!;
  for (let i = 0; i < 46; i++) {
    const a = 128 + (rand(i) - 0.5) * 150, b = 150 + (rand(i + 50) - 0.6) * 70, r = 18 + rand(i + 99) * 34, g = x.createRadialGradient(a, b, 0, a, b, r);
    g.addColorStop(0, 'rgba(255,255,255,.42)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256);
  }
  return new THREE.CanvasTexture(cv);
}, []);
const Sky = () => {
  const m = useMemo(() => new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false, fog: false,
    vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'varying vec3 d;void main(){float h=normalize(d).y;vec3 a=vec3(.80,.90,.95),b=vec3(.27,.56,.83),c=vec3(.06,.24,.52);vec3 k=mix(a,b,smoothstep(-.02,.22,h));k=mix(k,c,smoothstep(.2,.7,h));gl_FragColor=vec4(k,1.);}'}), []);
  return <mesh material={m} scale={1500}><sphereGeometry args={[1, 32, 24]} /></mesh>;
};
const Curve: React.FC<{pts: number[][]; color: string; r: number; t: number}> = ({pts, color, r, t}) => {
  const g = useMemo(() => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((q) => new THREE.Vector3(...(q as [number, number, number])))), 120, r, 10), []);
  g.setDrawRange(0, Math.floor((g.index!.count * t) / 60) * 60);
  return <mesh geometry={g}><meshBasicMaterial color={color} toneMapped={false} fog={false} /></mesh>;
};

export const A1Stall3D: React.FC = () => {
  const f = useCurrentFrame(), st = state(f), {bank, s, last} = st, B = beats(ID);
  const ground = useGround(), rwy = useRunway(), puff = usePuff();
  const rad = (bank * Math.PI) / 180, W = 3.3, L = W / Math.cos(rad), final = f >= last;
  const vec = p(f, s(3), s(3) + 14) * (1 - p(f, s(6) - 8, s(6))), comp = p(f, s(3) + 26, s(3) + 46) * (1 - p(f, s(5) - 8, s(5)));
  const grow = p(f, s(3) + B[3].voice * 0.55, s(3) + B[3].voice * 0.9), lift = mix(W, L, grow);
  const c = cam(st), xy = (x: number, y: number, z = 0) => { const v = new THREE.Vector3(x, y, z).project(c); return {x: (v.x * 0.5 + 0.5) * 1080, y: (-v.y * 0.5 + 0.5) * 1920}; };
  const tipOf = (len: number) => xy(Math.sin(rad) * len, Math.cos(rad) * len + 0.4);
  const speed = final ? 0 : vs(bank), shake = final ? 0 : p(f, s(1) + 24, s(1) + 34) * (1 - p(f, s(2) - 4, s(2) + 6));
  const wob = Math.sin(f * 2.1) * 0.012 * shake, groundY = final ? -30 : -95;
  const numTop = f < s(3) + 6 || (f >= s(5) - 4 && !final);
  const Lb: React.FC<{q: {x: number; y: number}; o: number; color: string; dx?: number; dy?: number; children: React.ReactNode; size?: number}> = ({q, o, color, dx = 0, dy = 0, children, size = 46}) => (
    <div dir="rtl" style={{position: 'absolute', left: q.x + dx, top: q.y + dy, transform: 'translate(-50%,-50%)', opacity: o, fontFamily: F.heebo, fontWeight: 900, fontSize: size, color, whiteSpace: 'nowrap', textShadow: '0 3px 14px rgba(8,28,56,.75), 0 0 3px rgba(8,28,56,.9)'}}>{children}</div>
  );
  return (
    <AbsoluteFill style={{background: '#4b8fd0'}}>
      <ThreeCanvas width={1080} height={1920} shadows camera={{fov: 40}} gl={{antialias: true}}>
        <Cam st={st} />
        <Sky />
        <fog attach="fog" args={['#CFE4EF', 140, 900]} />
        <hemisphereLight args={['#dceeff', '#8a9a62', 1.5]} />
        <directionalLight position={[14, 24, 16]} intensity={2.7} color="#FFF3DC" castShadow shadow-mapSize={[1024, 1024]} shadow-camera-left={-8} shadow-camera-right={8} shadow-camera-top={8} shadow-camera-bottom={-8} shadow-bias={-0.0008} shadow-normalBias={0.03} />
        <group rotation={[0, final ? 0 : f * 0.004, 0]}>
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, groundY, 0]}><planeGeometry args={[2400, 2400]} /><meshStandardMaterial map={ground} roughness={1} /></mesh>
          {!final && Array.from({length: 26}, (_, i) => {
            const a = rand(i) * 6.28, r = 130 + rand(i + 40) * 330, w = 50 + rand(i + 80) * 80;
            return <sprite key={i} position={[Math.cos(a) * r, -28 + rand(i + 20) * 62, Math.sin(a) * r]} scale={[w, w * 0.62, 1]}><spriteMaterial map={puff} transparent depthWrite={false} opacity={0.85} fog={false} /></sprite>;
          })}
        </group>
        {final && (
          <group>
            <mesh rotation={[-Math.PI / 2, 0, -Math.PI / 2]} position={[86, groundY + 0.15, 62]}><planeGeometry args={[13, 120]} /><meshStandardMaterial map={rwy} roughness={0.9} /></mesh>
            <Curve pts={[[0, -0.2, 0], [0.5, -5, 18], [4, -12, 40], [14, -21, 59], [40, -29.7, 62]]} color="#FFFFFF" r={0.28} t={p(f, last + 4, last + 34)} />
            <Curve pts={[[0, -0.2, 0], [2.5, -3, 11], [8, -9, 20], [14, -18, 23], [16, -29.6, 20]]} color={RED} r={0.36} t={p(f, last + 44, last + 74)} />
          </group>
        )}
        <group rotation={[final ? 0.12 : 0.03, final ? 0.06 : 0, -rad + wob]} position={[0, 0, 0]}>
          <Trainer frame={f} aileron={keys(f, [[s(1) - 4, 0], [s(1) + 8, 0.28], [s(1) + 30, 0]])} />
        </group>
        {vec > 0 && (
          <group position={[0, 0.4, 1.6]}>
            <group rotation={[0, 0, -rad]} scale={[1, vec, 1]}><Arrow len={lift} color={YEL} w={0.15} /></group>
            <group rotation={[0, 0, Math.PI]} scale={[1, vec, 1]}><Arrow len={W} color="#FFFFFF" w={0.12} /></group>
            {comp > 0 && <group rotation={[0, 0, -Math.PI / 2]} scale={[1, comp, 1]}><Arrow len={Math.max(0.2, lift * Math.sin(rad))} color={RED} w={0.1} /></group>}
          </group>
        )}
      </ThreeCanvas>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(6,26,56,.42), rgba(6,26,56,0) 34%, rgba(6,20,30,0) 60%, rgba(6,20,30,.55))'}} />
      {numTop && (
        <div dir="rtl" style={{position: 'absolute', top: 210, width: '100%', textAlign: 'center', color: '#fff', fontFamily: F.heebo, opacity: f < s(5) - 4 ? 1 - p(f, s(3) - 6, s(3) + 4) : p(f, s(5) - 4, s(5) + 6)}}>
          <div style={{fontWeight: 800, fontSize: 50, opacity: 0.95}}>מהירות הזדקרות</div>
          <div style={{fontWeight: 900, fontSize: 300, lineHeight: 0.98, color: speed > 60 ? YEL : '#fff', fontVariantNumeric: 'tabular-nums', transform: `translateX(${Math.sin(f * 2.4) * 5 * shake}px)`}}>
            {Math.round(f >= s(5) - 4 ? mix(50, 70.71, p(f, s(5) + 6, s(5) + 40, inOut)) : speed)}<span style={{fontSize: 84, marginRight: 18}}>קשר</span>
          </div>
        </div>
      )}
      {f >= s(5) && !final && <div style={{position: 'absolute', top: 612, width: '100%', textAlign: 'center', fontFamily: F.heebo, fontWeight: 900, fontSize: 92, color: '#0B2A52', opacity: p(f, s(5) + 34, s(5) + 44)}}><span dir="ltr" style={{background: YEL, borderRadius: 16, padding: '2px 34px'}}>+41%</span></div>}
      {f >= s(2) && f < s(5) && (() => {
        const o = p(f, s(2) + 14, s(2) + 26) * (1 - p(f, s(5) - 8, s(5))), q = xy(0, 0.4), R = 330, a0 = Math.PI * 1.0, a1 = a0 + rad, arc = p(f, s(2) + 16, s(2) + 34);
        const P = (a: number, r: number) => `${q.x + Math.cos(a) * r},${q.y + Math.sin(a) * r}`;
        return (
          <svg width={1080} height={1920} style={{position: 'absolute', opacity: o * (1 - p(f, s(3), s(3) + 10))}}>
            <line x1={90} x2={990} y1={q.y} y2={q.y} stroke="#fff" strokeWidth={5} strokeDasharray="18 14" />
            <path d={`M${P(a0, R)} A${R},${R} 0 0 1 ${P(mix(a0, a1, arc), R)}`} fill="none" stroke={YEL} strokeWidth={14} strokeLinecap="round" />
            <text x={q.x - 400} y={q.y - 150} fontFamily="Heebo" fontWeight={900} fontSize={120} fill={YEL} textAnchor="middle" style={{paintOrder: 'stroke'}} stroke="rgba(8,28,56,.55)" strokeWidth={10}>{Math.round(bank * arc)}°</text>
          </svg>
        );
      })()}
      {vec > 0 && !final && (<>
        <Lb q={tipOf(lift + 0.4)} o={vec} color={YEL} dx={-30} dy={-34} size={58}>עילוי</Lb>
        <Lb q={xy(0, 0.4 - W - 0.5)} o={vec} color="#fff" dy={26}>משקל</Lb>
        {comp > 0 && <Lb q={xy(lift * Math.sin(rad), 0.4)} o={comp} color="#FFB3A6" dy={58} dx={-60}>הצידה</Lb>}
      </>)}
      {f >= s(4) && f < s(5) && (
        <div style={{position: 'absolute', top: 200, width: '100%', textAlign: 'center', fontFamily: F.heebo, fontWeight: 900, fontSize: 330, lineHeight: 1, color: '#fff', opacity: 1 - p(f, s(5) - 8, s(5)), transform: `scale(${mix(1.5, 1, p(f, s(4) + 20, s(4) + 30))})`, filter: `opacity(${p(f, s(4) + 20, s(4) + 26)})`, textShadow: '0 8px 40px rgba(6,26,56,.5)'}} dir="ltr">2G</div>
      )}
      {final && (<>
        <Lb q={{x: 540, y: 270}} o={p(f, last + 14, last + 26)} color="#fff" size={58}>פנייה רגילה לפיינל</Lb>
        <Lb q={{x: 540, y: 360}} o={p(f, last + 50, last + 60)} color="#FF8674" size={58}>מהדקים ומזדקרים</Lb>
      </>)}
      <Captions id={ID} style={{top: 1335, fontFamily: F.heebo, fontWeight: 900, fontSize: 82, lineHeight: 1.12, color: '#fff', textShadow: '0 4px 0 rgba(6,20,40,.55), 0 6px 26px rgba(6,20,40,.65)'}} hot={{color: YEL}} />
      <Voice id={ID} />
      <Bed s="bed_prop" id={ID} v={0.11} /><Bed s="pulse_100" id={ID} v={0.13} from={s(1)} /><Bed s="pad_tense" id={ID} v={0.08} from={s(2)} />
      <Sfx at={s(1) - 4} s="whoosh_low" v={0.6} /><Sfx at={s(1) + 26} s="stall_horn" v={0.2} /><Sfx at={s(2) + 14} s="whoosh" v={0.35} />
      <Sfx at={s(3)} s="tick" v={0.5} /><Sfx at={s(3) + 28} s="whoosh" v={0.3} /><Sfx at={s(4) + 20} s="boom" v={0.75} /><Sfx at={s(5) + 36} s="stamp" v={0.6} />
      <Sfx at={last - 6} s="whoosh_down" v={0.45} /><Sfx at={last + 46} s="stall_horn" v={0.26} /><Sfx at={length(ID) - 34} s="boom" v={0.6} />
    </AbsoluteFill>
  );
};
