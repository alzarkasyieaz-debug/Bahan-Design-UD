import { continueRender, delayRender, staticFile } from 'remotion';

const faces: [string, string, string, string][] = [
  ['Cormorant Garamond', 'cormorant-garamond-latin-500-normal.woff2', '500', 'normal'],
  ['Cormorant Garamond', 'cormorant-garamond-latin-600-normal.woff2', '600', 'normal'],
  ['Cormorant Garamond', 'cormorant-garamond-latin-700-normal.woff2', '700', 'normal'],
  ['Cormorant Garamond', 'cormorant-garamond-latin-500-italic.woff2', '500', 'italic'],
  ['Cormorant Garamond', 'cormorant-garamond-latin-600-italic.woff2', '600', 'italic'],
  ['Cormorant Garamond', 'cormorant-garamond-latin-700-italic.woff2', '700', 'italic'],
  ['Cinzel', 'cinzel-latin-500-normal.woff2', '500', 'normal'],
  ['Cinzel', 'cinzel-latin-700-normal.woff2', '700', 'normal'],
  ['Playfair Display', 'playfair-display-latin-400-normal.woff2', '400', 'normal'],
  ['Playfair Display', 'playfair-display-latin-700-normal.woff2', '700', 'normal'],
  ['Playfair Display', 'playfair-display-latin-400-italic.woff2', '400', 'italic'],
  ['Playfair Display', 'playfair-display-latin-700-italic.woff2', '700', 'italic'],
  ['Great Vibes', 'great-vibes-latin-400-normal.woff2', '400', 'normal'],
];

if (typeof document !== 'undefined') {
  const handle = delayRender('Memuatkan fon');
  Promise.all(
    faces.map(([family, file, weight, style]) =>
      new FontFace(family, `url(${staticFile(`fonts/${file}`)}) format('woff2')`, { weight, style })
        .load()
        .then((f) => (document.fonts as any).add(f)),
    ),
  )
    .then(() => continueRender(handle))
    .catch((e) => {
      console.error(e);
      continueRender(handle);
    });
}
