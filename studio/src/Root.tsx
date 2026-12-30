import React from 'react';
import {Composition} from 'remotion';
import './lib/fonts';
import {FPS, length} from './lib/timeline';
import {N1Ghost} from './concepts/N1Ghost';
import {N2Door} from './concepts/N2Door';
import {N3Blade} from './concepts/N3Blade';
import {N4Roof} from './concepts/N4Roof';
import {N5Glide} from './concepts/N5Glide';
import {N6Clouds} from './concepts/N6Clouds';
import {P1Race} from './concepts/P1Race';
import {P2Lift} from './concepts/P2Lift';
import {P3Bolt} from './concepts/P3Bolt';
import {P4Bird} from './concepts/P4Bird';

const all: [string, React.FC][] = [['n1-ghost', N1Ghost], ['n2-door', N2Door], ['n3-blade', N3Blade], ['n4-roof', N4Roof], ['n5-glide', N5Glide], ['n6-clouds', N6Clouds],
  ['p1-race', P1Race], ['p2-lift', P2Lift], ['p3-bolt', P3Bolt], ['p4-bird', P4Bird]];
export const Root: React.FC = () => (
  <>{all.map(([id, C]) => <Composition key={id} id={id} component={C} durationInFrames={length(id)} fps={FPS} width={1080} height={1920} />)}</>
);
