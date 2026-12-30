import {globSync, existsSync} from 'node:fs';
/** Uses a pre-installed headless Chrome when there is one; otherwise Remotion downloads its own. */
export const browserPath = () => process.env.CHROME_HEADLESS ?? globSync('/opt/pw-browsers/chromium_headless_shell-*/*/chrome-headless-shell').find((x) => existsSync(x)) ?? null;
