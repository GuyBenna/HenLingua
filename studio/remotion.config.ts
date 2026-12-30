import {Config} from '@remotion/cli/config';
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(92);
Config.setOverwriteOutput(true);
// Software WebGL, so the 3D scenes also render on machines without a graphics card.
Config.setChromiumOpenGlRenderer('swangle');
