import React, {useMemo} from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {contours} from 'd3-contour';
import {createNoise2D} from 'simplex-noise';
import {F} from '../lib/fonts';
import {beats, length, voiceStart} from '../lib/timeline';
import {inOut, keys, mix, p, rand} from '../lib/anim';
import {Bed, Captions, Sfx, Voice} from '../lib/ui';

const ID = 'c2-microburst-chart';
const BLUE = '#1C3F94', MAG = '#A3195B', INK = '#22252B', RED = '#D92B1F', CYAN = '#0A84C6', BOX = '#FFFEF8';
const MW = 1600, MH = 2600, BX = 800, BY = 1290; // map size; burst centre
const KM = 118; // pixels in a kilometre, so the 4 km outflow ring is drawn to the same scale as the scale bar
const RWY = {x: 800, y: 700};

const useTerrain = () => useMemo(() => {
  const n2 = createNoise2D(() => 0.37), W = 134, H = 268, vals: number[] = [];
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
    const x = i / 34, y = j / 34, flat = Math.exp(-(((i * 12 - 800) / 330) ** 2)); // a flat corridor for the approach
    const e = 0.5 + 0.36 * n2(x * 0.8, y * 0.8) + 0.16 * n2(x * 2 + 9, y * 2) + 0.06 * n2(x * 4.6, y * 4.6 + 3);
    vals.push(e * (1 - 0.62 * flat) + 0.14 * flat + (i / W) * 0.12);
  }
  const lv = Array.from({length: 16}, (_, i) => 0.06 + i * 0.062);
  const path = (c: {coordinates: number[][][][]}) => c.coordinates.map((poly) => poly.map((r) => 'M' + r.map(([a, b]) => `${(a * 12).toFixed(1)},${(b * 12).toFixed(1)}`).join('L') + 'Z').join('')).join('');
  return contours().size([W, H]).thresholds(lv)(vals).map((c, i) => ({d: path(c as never), i}));
}, []);
const TINT = ['#D3E3B4', '#D3E3B4', '#D8E5B8', '#DDE7BB', '#E4E9BD', '#EDEBBD', '#F2E7B2', '#F3DFA2', '#F0D392', '#EAC581', '#E3B673', '#DAA665', '#CF965A', '#C48850', '#B97B47', '#AE7040'];

/** A wind barb by the book: the staff points to where the wind comes from, and the feathers sit clockwise of it. */
const Barb: React.FC<{x: number; y: number; from: number; kt: number; o: number; c: string; k?: number}> = ({x, y, from, kt, o, c, k = 1}) => {
  const full = Math.floor(kt / 10), half = kt % 10 >= 5;
  return (
    <g transform={`translate(${x},${y}) rotate(${from}) scale(${k})`} opacity={o} stroke={c} strokeWidth={6} strokeLinecap="round" fill="none">
      <circle r={7} fill={c} /><path d="M0,0 V-92" />{Array.from({length: full}, (_, i) => <path key={i} d={`M0,${-92 + i * 14} L30,${-104 + i * 14}`} />)}{half && <path d={`M0,${-92 + full * 14} L16,${-98 + full * 14}`} />}
    </g>
  );
};
/** Leading edge of the outflow, drawn like a cold front: triangles point the way the air is moving. */
const Front: React.FC<{x: number; y: number; r: number; o: number; w?: number; seed?: number}> = ({x, y, r, o, w = 9, seed = 0}) => {
  const R = (a: number) => r * (1 + 0.035 * Math.sin(a * 3 + seed) + 0.025 * Math.sin(a * 7 + 1 + seed)), pt = (a: number, q = 0) => [x + Math.cos(a) * (R(a) + q), y + Math.sin(a) * (R(a) + q)];
  const n = Math.max(8, Math.round(r / 13)), th = Math.min(26, r * 0.13);
  return (
    <g opacity={o}><path d={'M' + Array.from({length: 121}, (_, i) => pt((i / 120) * 6.2832).join(',')).join('L') + 'Z'} fill="rgba(10,132,198,.13)" stroke={CYAN} strokeWidth={w} />
      {Array.from({length: n}, (_, i) => { const a = (i / n) * 6.2832, d = (th * 0.8) / r; return <path key={i} d={`M${pt(a - d)} L${pt(a, th * 1.25)} L${pt(a + d)} Z`} fill={CYAN} />; })}
    </g>
  );
};
const JetTop: React.FC<{c?: string}> = ({c = INK}) => (<path d="M0,-74 C8,-66 11,-50 11,-34 L78,16 V32 L11,8 L8,48 L30,66 V76 L0,68 L-30,76 V66 L-8,48 L-11,8 L-78,32 V16 L-11,-34 C-11,-50 -8,-66 0,-74 Z" fill={c} stroke={BOX} strokeWidth={7} strokeLinejoin="round" paintOrder="stroke" />);
const Tag: React.FC<{x: number; y: number; w: number; h?: number; c: string; children: React.ReactNode; o?: number; s?: number; k?: number}> = ({x, y, w, h = 78, c, children, o = 1, s = 52, k = 1}) => (
  <g transform={`translate(${x},${y}) scale(${k})`} opacity={o}><rect x={-w / 2} y={-h / 2} width={w} height={h} fill={BOX} stroke={c} strokeWidth={6} /><text textAnchor="middle" dominantBaseline="central" y={3} direction="rtl" fontFamily="Heebo" fontWeight={900} fontSize={s} fill={c}>{children}</text></g>
);
const Field: React.FC<{x: number; y: number; rot?: number; k?: number; name: string; freq: string}> = ({x, y, rot = 0, k = 1, name, freq}) => (
  <g transform={`translate(${x},${y})`}><g transform={`rotate(${rot}) scale(${k})`}><rect x={-26} y={-118} width={52} height={236} fill={INK} stroke={BOX} strokeWidth={7} /><path d="M0,-96 V96" stroke="#fff" strokeWidth={5} strokeDasharray="20 14" />{[-1, 1].map((q) => <path key={q} d={`M-17,${q * 105} h7 M-5,${q * 105} h7 M7,${q * 105} h7`} stroke="#fff" strokeWidth={13} />)}</g>
    <g transform={`translate(${188 * k},${-52 * k})`} fontFamily="Heebo" fontWeight={800} fill={BLUE} textAnchor="middle"><text fontSize={38} direction="rtl" stroke={BOX} strokeWidth={9} paintOrder="stroke">{name}</text><text y={42} fontSize={34} stroke={BOX} strokeWidth={9} paintOrder="stroke">{freq}</text></g></g>
);

export const C2Chart: React.FC = () => {
  const f = useCurrentFrame(), B = beats(ID), s = (i: number) => B[i].from, v = (i: number, t: number) => voiceStart(B[i]) + B[i].voice * t, end = length(ID), terrain = useTerrain();
  const cx = keys(f, [[0, 800], [s(5), 800], [s(5) + 26, 800]]), cy = keys(f, [[0, 1290], [s(2) - 6, 1290], [s(2) + 16, 1300], [s(3) - 6, 1300], [s(3) + 24, 1230], [s(5) - 6, 1200], [s(5) + 28, 1490]]);
  const z = keys(f, [[0, 1.34], [s(1), 1.42], [s(2) - 4, 1.36], [s(2) + 18, 1.42], [s(3) - 6, 1.42], [s(3) + 24, 0.98], [s(4) - 4, 1.0], [s(5) - 6, 1.04], [s(5) + 28, 0.78], [end, 0.76]]);
  const R = 2 * KM, grow = keys(f, [[0, 0.16], [v(0, 0.9), 0.42], [v(1, 0.35), 0.45], [v(1, 1), 1]]), r = R * grow;
  const drop = p(f, v(1, 0.05), v(1, 0.38), (t) => t * t), hit = f >= v(1, 0.38) ? Math.exp(-(f - v(1, 0.38)) / 9) : 0;
  const barbs = p(f, v(1, 0.55), v(1, 1)), ruler = p(f, v(2, 0.12), v(2, 0.34), inOut) * (1 - p(f, s(3) - 4, s(3) + 6)), life = p(f, v(2, 0.5), v(2, 0.62)) * (1 - p(f, s(3) - 4, s(3) + 6));
  // Approach from the bottom of the map to the runway at the top.
  const py = keys(f, [[s(3) + 6, 1990], [s(4), 1640], [v(4, 0.08), 1580], [v(4, 0.42), 1400], [v(4, 0.62), 1180], [v(4, 0.95), 1010]], (t) => t), late = f >= s(5) - 1;
  const plane = p(f, s(3) + 4, s(3) + 16) * (1 - p(f, s(5) - 6, s(5) + 4)), head = p(f, v(4, 0.02), v(4, 0.14)), tail = p(f, v(4, 0.42), v(4, 0.54)), diff = p(f, v(4, 0.74), v(4, 0.84)), out4 = 1 - p(f, s(5) - 6, s(5) + 4);
  const windAt = (y: number) => { const q = (y - BY) / (R * 0.62); return 45 * q * Math.exp(0.5 - 0.5 * q * q) * 1.0; }; // + is headwind for a northbound aircraft
  const strip = (sign: number) => { const ys = Array.from({length: 61}, (_, i) => BY + (sign > 0 ? 1 : -1) * (i / 60) * R * 1.9).filter((y) => y >= py); if (ys.length < 2) return ''; const X0 = BX + 330; return `M${X0},${ys[0]} L${ys.map((y) => `${X0 + windAt(y) * 3.1},${y}`).join('L')} L${X0},${ys.at(-1)} Z`; };
  const extra: [number, number, number, number][] = [[430, 1010, 150, 0], [1160, 1560, 175, 9], [470, 1660, 130, 18]];
  const hold = p(f, v(5, 0.5), v(5, 0.8), (t) => t), holdPath = 'M640,1980 a110,110 0 0 1 220,0 V2100 a110,110 0 0 1 -220,0 Z', ha = ((f - s(5)) * 5.4) % 931;
  const onHold = (d: number): [number, number, number] => { const L = 120, C = Math.PI * 110; if (d < C) { const a = Math.PI - d / 110; return [750 + Math.cos(a) * 110, 1980 - Math.sin(a) * 110, (d / 110) * 57.3]; } d -= C; if (d < L) return [860, 1980 + d, 180]; d -= L; if (d < C) { const a = d / 110; return [750 + Math.cos(a) * 110, 2100 + Math.sin(a) * 110, 180 + a * 57.3]; } d -= C; return [640, 2100 - d, 0]; };
  const [hx, hy, hr] = onHold(ha);
  return (
    <AbsoluteFill style={{background: '#D3E3B4'}}>
      <svg width={1080} height={1920}>
        <g transform={`translate(540,730) rotate(${keys(f, [[0, -3], [s(3), 1.5], [s(5), 0], [end, -1]])}) scale(${z}) translate(${-cx},${-cy})`}>
          <rect x={-800} y={-800} width={3200} height={4400} fill="#DDE7BB" />
          {terrain.map((c) => <path key={c.i} d={c.d} fill={TINT[c.i]} stroke="#B58A4E" strokeOpacity={0.5} strokeWidth={c.i % 4 === 0 ? 3 : 1.3} />)}
          <path d="M-60,2010 C240,1900 260,1720 520,1700 S980,1880 1180,1780 S1420,1500 1700,1520" fill="none" stroke="#6DB6DE" strokeWidth={13} /><path d="M1180,1780 C1220,1960 1120,2100 1190,2300 S1100,2520 1130,2700" fill="none" stroke="#6DB6DE" strokeWidth={8} />
          <path d="M1290,380 q120,-60 190,30 t30,190 q-90,80 -190,30 t-90,-130 q-10,-80 60,-120 Z" fill="#9FD3EC" stroke="#4E9CC8" strokeWidth={4} />
          <path d="M-60,560 C300,640 420,860 560,1120 S640,1760 330,2060 S180,2500 210,2700" fill="none" stroke={BOX} strokeWidth={15} /><path d="M-60,560 C300,640 420,860 560,1120 S640,1760 330,2060 S180,2500 210,2700" fill="none" stroke="#8A6A3C" strokeWidth={5} />
          <path d="M1640,1080 C1360,1100 1240,1240 1210,1420 S1300,1980 1640,2080" fill="none" stroke="#4b4b4b" strokeWidth={5} />{Array.from({length: 22}, (_, i) => { const a = i / 21, x = a < 0.4 ? mix(1640, 1235, a / 0.4) : a < 0.7 ? mix(1212, 1240, (a - 0.4) / 0.3) : 0; const y = a < 0.4 ? 1080 + (a / 0.4) ** 2 * 230 : mix(1330, 1700, (a - 0.4) / 0.3); return x ? <path key={i} d={`M${x - 9},${y - 9} l18,18`} stroke="#4b4b4b" strokeWidth={4} /> : null; })}
          {[[250, 1290, 1], [1480, 2330, 1.3], [1330, 880, 0.8], [330, 2280, 1.1]].map(([x, y, k], i) => <path key={i} transform={`translate(${x},${y}) scale(${k})`} d="M-60,-40 L10,-62 L58,-30 L70,24 L20,52 L-44,40 L-72,4 Z" fill="#FFE14D" stroke="#B99A10" strokeWidth={4} />)}
          {[400, 1200].map((x) => <g key={x}><line x1={x} x2={x} y1={-800} y2={3600} stroke={INK} strokeWidth={2.5} opacity={0.6} />{Array.from({length: 110}, (_, i) => <line key={i} x1={x - (i % 5 ? 6 : 12)} x2={x + (i % 5 ? 6 : 12)} y1={-200 + i * 30} y2={-200 + i * 30} stroke={INK} strokeWidth={2} opacity={0.6} />)}</g>)}
          {[420, 1240, 2060].map((y) => <g key={y}><line y1={y} y2={y} x1={-800} x2={2400} stroke={INK} strokeWidth={2.5} opacity={0.6} />{Array.from({length: 70}, (_, i) => <line key={i} y1={y - (i % 5 ? 6 : 12)} y2={y + (i % 5 ? 6 : 12)} x1={-300 + i * 30} x2={-300 + i * 30} stroke={INK} strokeWidth={2} opacity={0.6} />)}</g>)}
          <circle cx={RWY.x} cy={RWY.y} r={560} fill="none" stroke={BLUE} strokeWidth={9} strokeDasharray="38 18" opacity={0.75} /><circle cx={RWY.x} cy={RWY.y} r={300} fill="none" stroke={MAG} strokeWidth={14} opacity={0.35} />
          <Field x={RWY.x} y={RWY.y} name="שדה תעופה" freq="118.30" /><Field x={1270} y={2030} rot={62} k={0.85} name="חלופי" freq="122.50" />
          <path d={`M800,${RWY.y + 150} V1860`} stroke={MAG} strokeWidth={9} strokeDasharray="46 16 10 16" opacity={p(f, s(3), s(3) + 14)} />

          {/* the burst */}
          <Front x={BX} y={BY} r={r} o={1} />
          {Array.from({length: 26}, (_, i) => { const a = (i / 26) * 6.2832 + rand(i), k = ((f * 0.028 + rand(i + 40)) % 1), q = r * (0.12 + k * 0.84); return <path key={i} d={`M${BX + Math.cos(a) * q},${BY + Math.sin(a) * q} L${BX + Math.cos(a) * (q + r * 0.13)},${BY + Math.sin(a) * (q + r * 0.13)}`} stroke={BOX} strokeWidth={8} strokeLinecap="round" opacity={grow > 0.44 ? Math.sin(k * 3.14) * 0.95 : 0} />; })}
          {drop > 0 && drop < 1 && <circle cx={BX} cy={BY} r={mix(270, 46, drop)} fill="rgba(28,63,148,.22)" stroke={BLUE} strokeWidth={mix(4, 18, drop)} />}
          <circle cx={BX} cy={BY} r={46 + (1 - hit) * 150} fill="none" stroke={BOX} strokeWidth={26 * hit} opacity={hit} />
          <g transform={`translate(${BX},${BY}) scale(${1 + hit * 0.5})`}><circle r={40} fill={BLUE} stroke={BOX} strokeWidth={7} /><path d="M-15,-15 L15,15 M15,-15 L-15,15" stroke={BOX} strokeWidth={9} strokeLinecap="round" /></g>
          {Array.from({length: 8}, (_, i) => { const a = i * 45 + 22.5, q = R * 0.6, rad = (a * Math.PI) / 180; return <Barb key={i} x={BX + Math.sin(rad) * q} y={BY - Math.cos(rad) * q} from={a + 180} kt={45} c={BLUE} o={barbs * (1 - 0.45 * p(f, s(3), s(3) + 20)) * out4} k={0.8} />; })}
          {ruler > 0 && <g><path d={`M${BX - R * ruler},${BY + R + 66} H${BX + R * ruler} M${BX - R * ruler},${BY + R + 38} v56 M${BX + R * ruler},${BY + R + 38} v56`} stroke={RED} strokeWidth={10} /><Tag x={BX} y={BY + R + 66} w={200} c={RED} o={ruler} s={60}>4 ק״מ</Tag></g>}
          {life > 0 && <Tag x={BX} y={BY - R - 66} w={330} h={92} c={BLUE} o={life} s={60}>{`${Math.max(0, Math.round(15 * (1 - p(f, v(2, 0.62), v(2, 1.05), (t) => t))))} דקות`}</Tag>}

          {/* wind along the approach */}
          {f >= s(3) && out4 > 0 && <g opacity={out4}>
            <line x1={BX + 330} x2={BX + 330} y1={BY - R * 1.9} y2={BY + R * 1.9} stroke={INK} strokeWidth={5} opacity={p(f, s(3) + 10, s(3) + 26)} />
            <path d={strip(1)} fill={CYAN} opacity={0.85} /><path d={strip(-1)} fill={RED} opacity={0.88} />
            <Tag x={BX - 262} y={BY + R * 0.66} w={330} c={CYAN} o={head} k={mix(1.4, 1, head)}>45 באף</Tag><Tag x={BX - 262} y={BY - R * 0.66} w={330} c={RED} o={tail} k={mix(1.4, 1, tail)}>45 בגב</Tag>
            <Tag x={BX - 262} y={BY} w={280} h={124} c={INK} o={diff} s={104} k={mix(1.6, 1, diff)}>90</Tag>
          </g>}
          <g transform={`translate(${BX},${py}) scale(.92)`} opacity={plane}><JetTop /></g>

          {/* more of them, and the way out */}
          {late && extra.map(([x, y, q, d], i) => { const t = p(f, v(5, 0.06) + d, v(5, 0.06) + d + 26); return <g key={i}><Front x={x} y={y} r={Math.max(12, q * t)} o={t} w={8} seed={i * 2 + 1} /><g transform={`translate(${x},${y}) scale(${0.8 * t})`}><circle r={40} fill={BLUE} stroke={BOX} strokeWidth={7} /><path d="M-15,-15 L15,15 M15,-15 L-15,15" stroke={BOX} strokeWidth={9} strokeLinecap="round" /></g></g>; })}
          {late && <g><path d={holdPath} fill="none" stroke={MAG} strokeWidth={13} opacity={p(f, s(5), s(5) + 12)} /><path d="M860,2050 C960,2130 1060,2110 1160,2078" fill="none" stroke={MAG} strokeWidth={13} strokeDasharray="34 20" opacity={p(f, v(5, 0.78), v(5, 0.9))} /><g transform={`translate(${hx},${hy}) rotate(${hr}) scale(.9)`}><JetTop /></g>
            <Tag x={440} y={2040} w={270} c={MAG} o={p(hold, 0, 0.3)}>ממתינים</Tag></g>}
        </g>
      </svg>
      <AbsoluteFill style={{boxShadow: 'inset 0 0 160px rgba(60,50,20,.25)'}} />
      <div style={{position: 'absolute', left: 60, right: 60, top: 1306, height: 318, background: BOX, border: `8px solid ${BLUE}`, boxShadow: '0 14px 44px rgba(40,40,20,.3)'}} />
      <Captions id={ID} rise={0} dim={0.1} style={{top: 1306, height: 318, display: 'flex', alignItems: 'center', justifyContent: 'center', left: 96, right: 96, fontFamily: F.heebo, fontWeight: 800, fontSize: 70, lineHeight: 1.16, color: BLUE}} hot={{color: MAG, fontWeight: 900}} />
      <Voice id={ID} />
      <Bed s="pad_open" id={ID} v={0.16} /><Bed s="pulse_100" id={ID} v={0.14} from={s(1)} /><Bed s="bed_wind" id={ID} v={0.13} from={s(1)} />
      <Sfx at={v(1, 0.1)} s="whoosh_down" v={0.5} /><Sfx at={v(1, 0.38)} s="boom" v={0.65} /><Sfx at={v(1, 0.55)} s="whoosh_low" v={0.45} /><Sfx at={v(2, 0.14)} s="pencil" v={0.35} /><Sfx at={v(2, 0.52)} s="stamp" v={0.4} />
      <Sfx at={s(3) - 4} s="whoosh" v={0.35} /><Sfx at={v(4, 0.03)} s="stamp" v={0.55} /><Sfx at={v(4, 0.43)} s="stamp" v={0.55} /><Sfx at={v(4, 0.75)} s="boom" v={0.65} />
      <Sfx at={s(5) - 4} s="whoosh" v={0.35} />{extra.map(([, , , d], i) => <Sfx key={i} at={v(5, 0.06) + d} s="whoosh_down" v={0.28} rate={1 + i * 0.15} />)}<Sfx at={end - 34} s="chime" v={0.35} />
    </AbsoluteFill>
  );
};
