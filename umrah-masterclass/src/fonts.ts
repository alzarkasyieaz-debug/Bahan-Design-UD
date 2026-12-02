import { loadFont } from '@remotion/fonts';
import { staticFile } from 'remotion';
const fonts: [string, string, string][] = [
  ['Poppins', 'poppins-latin-600-normal.woff2', '600'],
  ['Poppins', 'poppins-latin-700-normal.woff2', '700'],
  ['Poppins', 'poppins-latin-800-normal.woff2', '800'],
  ['Inter', 'inter-latin-400-normal.woff2', '400'],
  ['Inter', 'inter-latin-500-normal.woff2', '500'],
  ['Inter', 'inter-latin-600-normal.woff2', '600'],
  ['Inter', 'inter-latin-700-normal.woff2', '700'],
  ['Rajdhani', 'rajdhani-latin-600-normal.woff2', '600'],
  ['Rajdhani', 'rajdhani-latin-700-normal.woff2', '700'],
  ['Amiri', 'amiri-arabic-400-normal.woff2', '400'],
  ['Amiri', 'amiri-arabic-700-normal.woff2', '700'],
];
export const fontsReady = Promise.all(
  fonts.map(([family, file, weight]) => loadFont({ family, url: staticFile(`fonts/${file}`), weight })),
);
