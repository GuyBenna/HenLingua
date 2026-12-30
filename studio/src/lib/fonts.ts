import '@fontsource/heebo/hebrew-500.css'; import '@fontsource/heebo/hebrew-800.css'; import '@fontsource/heebo/hebrew-900.css';
import '@fontsource/heebo/latin-500.css'; import '@fontsource/heebo/latin-800.css'; import '@fontsource/heebo/latin-900.css';
import '@fontsource/assistant/hebrew-400.css'; import '@fontsource/assistant/hebrew-600.css'; import '@fontsource/assistant/hebrew-800.css';
import '@fontsource/assistant/latin-400.css'; import '@fontsource/assistant/latin-600.css'; import '@fontsource/assistant/latin-800.css';
import '@fontsource/ibm-plex-sans-hebrew/hebrew-500.css'; import '@fontsource/ibm-plex-sans-hebrew/hebrew-700.css';
import '@fontsource/ibm-plex-sans-hebrew/latin-500.css'; import '@fontsource/ibm-plex-sans-hebrew/latin-700.css';
import '@fontsource/b612/latin-400.css'; import '@fontsource/b612/latin-700.css';
import '@fontsource/karantina/hebrew-700.css'; import './num.css'; // Karantina's 8 reads as a 0, so digits come from Anton
import '@fontsource/frank-ruhl-libre/hebrew-500.css'; import '@fontsource/frank-ruhl-libre/hebrew-800.css';
import '@fontsource/frank-ruhl-libre/latin-500.css'; import '@fontsource/frank-ruhl-libre/latin-800.css';
import '@fontsource/anton/latin-400.css';
import '@fontsource/barlow-condensed/latin-600.css'; import '@fontsource/barlow-condensed/latin-700.css';
import {continueRender, delayRender} from 'remotion';

export const F = {
  heebo: 'Heebo, sans-serif', assistant: 'Assistant, sans-serif', plex: '"IBM Plex Sans Hebrew", sans-serif',
  dial: 'B612, sans-serif', poster: 'Karantina, Num, sans-serif', num: 'Anton, sans-serif', barlow: '"Barlow Condensed", Heebo, sans-serif', frank: '"Frank Ruhl Libre", serif',
};
const need = ['500 40px Heebo','800 40px Heebo','900 40px Heebo','400 40px Assistant','600 40px Assistant','800 40px Assistant',
  '500 40px "IBM Plex Sans Hebrew"','700 40px "IBM Plex Sans Hebrew"','400 40px B612','700 40px B612','700 40px Karantina','400 40px Num','400 40px Anton','500 40px "Frank Ruhl Libre"','800 40px "Frank Ruhl Libre"','600 40px "Barlow Condensed"','700 40px "Barlow Condensed"'];
if (typeof document !== 'undefined') {
  const h = delayRender('fonts');
  Promise.all(need.map((f) => document.fonts.load(f, 'אבג ABC 123'))).finally(() => continueRender(h));
}
