export const FPS = 30;
export const s = (sec: number) => Math.round(sec * FPS);

// Babak: [mula, tamat] dalam frame (65 s = 1950 frame)
export const SCENES = {
  intro: [0, s(5)],          // 00:00–00:05 Watak hos memberi salam di kampung
  logo: [s(5), s(11)],       // 00:05–00:11 Logo reveal + tajuk kempen
  title: [s(11), s(16)],     // 00:11–00:16 Siri 1/10 + tajuk poster
  ayat: [s(16), s(29)],      // 00:16–00:29 Ayat al-Baqarah 43 (Arab)
  maksud: [s(29), s(37)],    // 00:29–00:37 Maksud (kinetic typography)
  nasihat: [s(37), s(55)],   // 00:37–00:55 4 nasihat solat x 4.5 s
  cta: [s(55), s(61)],       // 00:55–01:01 Hayati ayat, jaga solat, hidupkan jemaah + watak
  end: [s(61), s(65)],       // 01:01–01:05 End card logo + watak
} as const;

export const TOTAL = s(65);
