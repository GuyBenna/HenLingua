import React from 'react';
import {Composition} from 'remotion';
import './lib/fonts';
import {FPS, length} from './lib/timeline';
import {A1Stall3D} from './concepts/A1Stall3D';
import {A2Manual} from './concepts/A2Manual';
import {B1Cockpit} from './concepts/B1Cockpit';
import {B2Poster} from './concepts/B2Poster';
import {C1Storm} from './concepts/C1Storm';
import {C2Chart} from './concepts/C2Chart';

const all: [string, React.FC][] = [['a1-stall-3d', A1Stall3D], ['a2-stall-manual', A2Manual], ['b1-gimli-cockpit', B1Cockpit], ['b2-gimli-poster', B2Poster], ['c1-microburst-storm', C1Storm], ['c2-microburst-chart', C2Chart]];
export const Root: React.FC = () => (
  <>{all.map(([id, C]) => <Composition key={id} id={id} component={C} durationInFrames={length(id)} fps={FPS} width={1080} height={1920} />)}</>
);
