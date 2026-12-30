import React, {useMemo} from 'react';
import * as THREE from 'three';

/** Everything here is built from numbers: no downloaded model, so nothing to licence. Nose points to +z, left wing is +x. */
type Station = [z: number, cy: number, w: number, h: number];
const BODY: Station[] = [
  [2.28, -0.1, 0.34, 0.34], [2.18, -0.1, 0.72, 0.66], [1.95, -0.1, 0.94, 0.84], [1.4, -0.08, 1.06, 0.96], [0.98, -0.05, 1.1, 1.04],
  [0.72, 0.03, 1.12, 1.2], [0.32, 0.16, 1.13, 1.46], [-0.3, 0.17, 1.13, 1.48], [-1.0, 0.16, 1.08, 1.42], [-1.6, 0.1, 0.98, 1.14],
  [-2.3, 0.08, 0.76, 0.86], [-3.4, 0.1, 0.5, 0.6], [-4.6, 0.14, 0.24, 0.42], [-5.15, 0.17, 0.08, 0.3],
];
const at = (z: number): Station => {
  for (let i = 1; i < BODY.length; i++) if (z >= BODY[i][0]) {
    const a = BODY[i - 1], b = BODY[i], t = (a[0] - z) / (a[0] - b[0]);
    return [z, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t, a[3] + (b[3] - a[3]) * t];
  }
  return BODY.at(-1)!;
};
const pt = (s: Station, u: number, off = 0) => {
  const a = u * Math.PI * 2, c = Math.cos(a), n = Math.sin(a), e = 0.78; // superellipse: slightly boxy, like a trainer
  return [Math.sign(c) * Math.abs(c) ** e * (s[2] / 2 + off), s[1] + Math.sign(n) * Math.abs(n) ** e * (s[3] / 2 + off), s[0]];
};
const grid = (rows: number[][][]) => {
  const pos: number[] = [], idx: number[] = [], m = rows[0].length;
  rows.forEach((r) => r.forEach((q) => pos.push(q[0], q[1], q[2])));
  for (let i = 0; i < rows.length - 1; i++) for (let j = 0; j < m - 1; j++) {
    const a = i * m + j, b = a + 1, c = a + m, d = c + 1;
    idx.push(a, c, b, b, c, d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  return g;
};
const range = (a: number, b: number, n: number) => Array.from({length: n + 1}, (_, i) => a + ((b - a) * i) / n);
const patch = (z0: number, z1: number, u0: number, u1: number, off = 0.012, nz = 14, nu = 18) =>
  grid(range(z0, z1, nz).map((z) => range(u0, u1, nu).map((u) => pt(at(z), u, off))));
const foil = (chord: number, thick: number) => {
  const xs = range(0, 1, 16).map((t) => (1 - Math.cos(t * Math.PI)) / 2);
  const y = (x: number) => 5 * thick * (0.2969 * Math.sqrt(x) - 0.126 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4);
  const camber = (x: number) => 0.02 * (x < 0.4 ? (0.8 * x - x * x) / 0.16 : (0.2 + 0.8 * x - x * x) / 0.36);
  return [...xs.map((x) => [x, camber(x) + y(x)]).reverse(), ...xs.slice(1).map((x) => [x, camber(x) - y(x)])].map(([x, h]) => [x * chord, h * chord]);
};
const wing = (secs: {s: number; chord: number; le: number; y: number; t: number}[], vertical = false) =>
  grid(secs.map((q) => foil(q.chord, q.t).map(([x, h]) => (vertical ? [h, q.s, q.le - x] : [q.s, q.y + h, q.le - x]))));

const Arrow = ({len, color, w = 0.13}: {len: number; color: string; w?: number}) => {
  const head = Math.min(0.8, len * 0.5), l = Math.max(0.001, len - head);
  return (
    <group>
      <mesh position={[0, l / 2, 0]}><cylinderGeometry args={[w, w, l, 20]} /><meshBasicMaterial color={color} toneMapped={false} /></mesh>
      <mesh position={[0, l + head / 2, 0]}><coneGeometry args={[w * 2.9, head, 28]} /><meshBasicMaterial color={color} toneMapped={false} /></mesh>
    </group>
  );
};
export {Arrow};

export const Trainer: React.FC<{frame: number; aileron?: number; stripe?: string}> = ({frame, aileron = 0, stripe = '#E23B24'}) => {
  const g = useMemo(() => ({
    body: grid(range(2.28, -5.15, 90).map((z) => range(0, 1, 56).map((u) => pt(at(z), u)))),
    wind: patch(0.97, 0.36, 0.085, 0.415), sideL: patch(0.26, -0.42, 0.045, 0.125), sideR: patch(0.26, -0.42, 0.375, 0.455),
    sideL2: patch(-0.52, -1.12, 0.05, 0.12), sideR2: patch(-0.52, -1.12, 0.38, 0.45), rear: patch(-1.22, -1.72, 0.12, 0.38),
    strL: patch(2.12, -5.0, -0.045, 0.012, 0.008, 60, 4), strR: patch(2.12, -5.0, 0.488, 0.545, 0.008, 60, 4),
    wing: wing([{s: -5.5, chord: 1.02, le: 0.42, y: 0.93, t: 0.11}, {s: -5.3, chord: 1.12, le: 0.46, y: 0.92, t: 0.12}, {s: -2.7, chord: 1.63, le: 0.5, y: 0.86, t: 0.13}, {s: 0, chord: 1.63, le: 0.5, y: 0.82, t: 0.13}, {s: 2.7, chord: 1.63, le: 0.5, y: 0.86, t: 0.13}, {s: 5.3, chord: 1.12, le: 0.46, y: 0.92, t: 0.12}, {s: 5.5, chord: 1.02, le: 0.42, y: 0.93, t: 0.11}]),
    tip: (s: number) => wing([{s: s * 4.75, chord: 1.26, le: 0.475, y: 0.908, t: 0.135}, {s: s * 5.52, chord: 1.03, le: 0.425, y: 0.932, t: 0.125}]),
    stab: wing([{s: -1.72, chord: 0.72, le: -4.42, y: 0.2, t: 0.1}, {s: 0, chord: 1.15, le: -4.08, y: 0.2, t: 0.1}, {s: 1.72, chord: 0.72, le: -4.42, y: 0.2, t: 0.1}]),
    fin: wing([{s: 0.28, chord: 1.5, le: -3.9, y: 0, t: 0.09}, {s: 0.75, chord: 1.15, le: -4.25, y: 0, t: 0.1}, {s: 1.72, chord: 0.72, le: -4.85, y: 0, t: 0.1}], true),
  }), []);
  const paint = <meshStandardMaterial color="#F7F6F2" roughness={0.38} metalness={0.05} side={THREE.DoubleSide} />;
  const red = <meshStandardMaterial color={stripe} roughness={0.4} side={THREE.DoubleSide} />;
  const glass = <meshStandardMaterial color="#17324A" roughness={0.08} metalness={0.55} side={THREE.DoubleSide} />;
  const dark = <meshStandardMaterial color="#23282D" roughness={0.6} />;
  const rod = (a: number[], b: number[], r: number, k: string) => {
    const A = new THREE.Vector3(...(a as [number, number, number])), B = new THREE.Vector3(...(b as [number, number, number])), d = B.clone().sub(A);
    return <mesh key={k} castShadow position={A.clone().add(B).multiplyScalar(0.5)} quaternion={new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize())}><cylinderGeometry args={[r, r, d.length(), 10]} />{paint}</mesh>;
  };
  return (
    <group>
      <mesh geometry={g.body} castShadow receiveShadow>{paint}</mesh>
      {[g.strL, g.strR].map((x, i) => <mesh key={i} geometry={x}>{red}</mesh>)}
      {[g.wind, g.sideL, g.sideR, g.sideL2, g.sideR2, g.rear].map((x, i) => <mesh key={i} geometry={x}>{glass}</mesh>)}
      <mesh geometry={g.wing} castShadow receiveShadow>{paint}</mesh>
      {[-1, 1].map((s) => <mesh key={s} geometry={g.tip(s)} castShadow>{red}</mesh>)}
      <mesh geometry={g.stab} castShadow receiveShadow>{paint}</mesh>
      <mesh geometry={g.fin} castShadow>{red}</mesh>
      {[-1, 1].map((s) => rod([s * 0.52, -0.42, 0.1], [s * 2.75, 0.84, 0], 0.045, 'st' + s))}
      {[-1, 1].map((s) => rod([s * 0.4, -0.5, -0.35], [s * 1.18, -1.2, -0.35], 0.05, 'g' + s))}
      {rod([0, -0.5, 1.6], [0, -1.15, 1.72], 0.05, 'ng')}
      {[[1.22, -1.22, -0.35], [-1.22, -1.22, -0.35], [0, -1.2, 1.72]].map((q, i) => (
        <mesh key={i} position={q as [number, number, number]} rotation={[0, 0, Math.PI / 2]} castShadow><cylinderGeometry args={[0.21, 0.21, 0.15, 24]} />{dark}</mesh>
      ))}
      <mesh position={[0, -0.1, 2.42]} rotation={[Math.PI / 2, 0, 0]}><coneGeometry args={[0.17, 0.36, 24]} />{red}</mesh>
      <mesh position={[0, -0.1, 2.36]}><circleGeometry args={[0.98, 48]} /><meshBasicMaterial color="#dfe8ee" transparent opacity={0.16} side={THREE.DoubleSide} depthWrite={false} /></mesh>
      <group position={[0, -0.1, 2.37]} rotation={[0, 0, frame * 2.05]}>
        {[0, 1].map((k) => <mesh key={k} rotation={[0, 0, k * Math.PI]} position={[0, 0, 0]}><planeGeometry args={[0.13, 1.9]} /><meshBasicMaterial color="#2b3034" transparent opacity={0.34} side={THREE.DoubleSide} /></mesh>)}
      </group>
      <mesh position={[5.52, 0.95, 0]}><sphereGeometry args={[0.085, 12, 12]} /><meshBasicMaterial color="#ff2a2a" toneMapped={false} /></mesh>
      <mesh position={[-5.52, 0.95, 0]}><sphereGeometry args={[0.085, 12, 12]} /><meshBasicMaterial color="#19e07a" toneMapped={false} /></mesh>
      {[-1, 1].map((s) => <mesh key={'a' + s} position={[s * 4, 0.885, -0.78]} rotation={[s * aileron, 0, 0]}><boxGeometry args={[2.1, 0.03, 0.34]} />{paint}</mesh>)}
    </group>
  );
};
