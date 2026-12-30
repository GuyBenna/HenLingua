import React from 'react';
/** Side view of a twin-engine airliner, nose to the left, 1000 units long, centred on the fuselage line. */
export const JetSide: React.FC<{body: string; shade?: string; stripes?: string[]; glass?: string; fin?: string; wing?: string; engine?: string; windows?: string; flat?: boolean; gear?: boolean}> = ({body, shade = 'rgba(0,0,0,.16)', stripes = [], glass = '#1B1F4A', fin = body, wing = body, engine = body, windows = glass, flat, gear}) => {
  const B = 'M0,8 C8,-20 48,-46 130,-49 L750,-49 C850,-47 940,-30 1000,-18 L1000,-9 C930,14 850,45 740,49 L140,49 C62,49 6,34 0,8 Z';
  return (
    <g>
      <path d="M842,-34 L958,-82 L992,-82 L946,-18 Z" fill={flat ? wing : shade} />
      <path d="M770,-46 C812,-58 842,-88 902,-206 L972,-206 L956,-22 Z" fill={fin} />
      <path d={B} fill={body} />
      <clipPath id="jetbody"><path d={B} /></clipPath>
      <g clipPath="url(#jetbody)">{stripes.map((c, i) => <path key={i} d={`M-10,${2 + i * 13} L640,${2 + i * 13} C790,${2 + i * 13} 850,${-40 + i * 13} 960,${-150 + i * 13} L1020,${-150 + i * 13} L1020,${-137 + i * 13} L970,${-137 + i * 13} C860,${-26 + i * 13} 800,${15.5 + i * 13} 640,${15.5 + i * 13} L-10,${15.5 + i * 13} Z`} fill={c} />)}{!flat && <path d="M-10,34 L1010,10 L1010,60 L-10,60 Z" fill={shade} />}</g>
      <path d="M42,-20 L62,-36 L104,-39 L104,-20 Z" fill={glass} />
      {Array.from({length: 40}, (_, i) => (i === 13 || i === 27 ? null : <rect key={i} x={150 + i * 15.4} y={-22} width={8} height={12} rx={3.5} fill={windows} />))}
      <path d="M385,96 a16,26 0 0 1 16,-34 L520,62 C548,66 562,80 566,88 L520,112 L400,114 Z" fill={engine} /><ellipse cx={398} cy={88} rx={9} ry={26} fill={glass} />
      <path d="M372,24 C420,20 560,18 596,24 L742,128 L700,130 Z" fill={wing} />{!flat && <path d="M372,24 L700,130 L742,128 L560,44 Z" fill={shade} />}
      {gear && <g stroke={glass} strokeWidth={9} fill={glass}><path d="M150,46 V104 M560,60 V126" /><circle cx={150} cy={108} r={14} /><circle cx={545} cy={130} r={17} /><circle cx={580} cy={130} r={17} /></g>}
    </g>
  );
};
/** Head-on view, 1000 units of wingspan. */
export const JetFront: React.FC<{body: string; dark: string; wing: string; stripe?: string; gear?: boolean}> = ({body, dark, wing, stripe, gear}) => (
  <g>
    <path d="M-9,-60 L-5,-222 L5,-222 L9,-60 Z" fill={stripe ?? wing} /><path d="M-190,-52 L0,-66 L190,-52 L190,-45 L0,-46 L-190,-45 Z" fill={wing} />
    <path d="M-500,-46 L-60,18 L60,18 L500,-46 L500,-38 L70,52 L-70,52 L-500,-38 Z" fill={wing} />
    {[-1, 1].map((k) => <g key={k} transform={`translate(${k * 178},58)`}><circle r={40} fill={body} /><circle r={31} fill={dark} /><circle r={9} fill={body} /></g>)}
    {gear && <g fill={dark}><rect x={-8} y={60} width={16} height={54} /><rect x={-15} y={92} width={30} height={34} rx={8} />{[-1, 1].map((k) => <g key={k}><rect x={k * 104 - 9} y={40} width={18} height={78} /><rect x={k * 104 - 26} y={94} width={52} height={38} rx={10} /></g>)}</g>}
    <circle r={70} fill={body} /><path d="M-46,-24 Q0,-50 46,-24 L38,-4 Q0,-16 -38,-4 Z" fill={dark} />{stripe && <path d="M-69,12 Q0,34 69,12 L67,24 Q0,48 -67,24 Z" fill={stripe} />}
  </g>
);
