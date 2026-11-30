# Professional Trainer Profile — Zulhafeez Ahmad Zahidi (Ustaz Designer)

An interactive HTML5 digital profile (16:9, 1920×1080 design canvas) for the **Founder & Master Trainer of UD Creative Empire**, plus a ~2-minute cinematic MP4 showreel.

## How to open

- **Easiest:** open `index.html` in Chrome / Edge / Safari / Firefox. It works offline, because the fonts and images are stored locally.
- **To share online:** upload the whole `trainer-profile/` folder to any static hosting (GitHub Pages, Netlify, cPanel).
- URL parameters: `?autoplay=1` (start auto play), `?slide=7` (start at a given scene), `#5` (scene 5), `?orientation=portrait|landscape` (force a layout).

## Controls

| Control | Button | Key |
|---|---|---|
| Next / previous scene | ‹ › | `→` `←` (or leave the slide, swipe on touchscreens) |
| Auto Play | ▶ (centre) | `Space` |
| Pause / play animation | ‖ | `P` |
| Reduced Motion Mode | ◎ | `R` (also follows the OS `prefers-reduced-motion` setting) |
| Sound (synthesized ambient + transition effects) | 🔈 | `S` |
| Fullscreen | ⤢ | `F` |
| Scene list | ☰ | `M` |
| Download PDF (print mode, no animation) | ⤓ | — |
| Jump to a scene | progress bar / menu | `1`–`9`, `0`, `Home`, `End` |

The progress bar is clickable. The controls hide automatically when there is no activity.

## Responsive

- **Desktop / tablet landscape:** the 1920×1080 canvas is scaled to fit the screen.
- **Phone / portrait tablet:** switches automatically to a **1080×1920** canvas with layouts rearranged for vertical reading (vertical timeline, stacked cards).

## Updating information — `js/config.js`

Fill in the real details here only:

- `contact.phoneDisplay`, `contact.whatsappNumber`, `contact.email`, `contact.website`, and so on.
- `bookingUrl` — link for the **Book a Training** button (if empty, the button uses WhatsApp).
- `logo` — path to the original UD Creative Empire logo (e.g. `assets/img/logo-ud.png`). If empty, a typographic wordmark is used.
- `certificates` / `testimonials` — **real** certificate scans and testimonials. The gallery only appears when items exist.

While a contact is still empty, the profile shows a placeholder (`[No. Telefon]`) and its button shows a "link not yet updated" notice. No fake link is created.

## Scene structure

| # | Scene | Main animation |
|---|---|---|
| 01 | The Future Begins | Particles form an AI network around the emblem, digital scanning, 3D letter-by-letter typography, light sweep |
| 02 | Introducing the Master Trainer | Spotlight, holographic photo scanning, parallax, metallic name, Ustaz Designer gold badge |
| 03 | Professional Journey | Timeline drawn with a flowing light trail, nodes and cards appearing in sequence |
| 04 | Five Pillars of Expertise | Trainer at the centre, rotating rings, 5 holographic panels, glowing connection lines |
| 05 | Technology Ecosystem | Floating orbital interface: ChatGPT, Claude AI, Gemini, Canva, CapCut, Meta Ads, TikTok Ads |
| 06 | Training Philosophy | Kinetic typography LEARN. CREATE. APPLY. TRANSFORM. + training approach |
| 07 | Training Programmes | Carousel of 9 programmes with category filter, automatic movement + buttons/swipe |
| 08 | Training Experience | Photo montage with dynamic masking + Ken Burns |
| 09 | Professional Credentials | Gold metallic-framed cards (3D flip) |
| 10 | Who Should Attend | 8 audience cards with floating icons |
| 11 | The Brand Promise | Gold tagline, cinematic light rays, slow zoom |
| 12 | Closing & CTA | Book a Training, View Programmes, Download Profile, Contact Us, WhatsApp |

## Content accuracy

- All photos are **original photos** cropped from the posters supplied (`assets/source/`). The face is not generated or edited.
- Credentials shown are only those stated: HRD Corp Accredited Trainer, TTT, Tahfiz al-Quran & Arabic education (Al-Azhar, Egypt), book author & module developer, Founder & Master Trainer of UD Creative Empire.
- No statistics, client names, dates or awards were invented. The Professional Journey timeline is **thematic** (no years), because dates were not provided.
- Software brands are shown as text labels with generic icons, not official logos.
- Scene 08 uses only the photos available (the trainer presenting). For hands-on / group discussion visuals, add real photos to `assets/img/` and replace the `src` values in `index.html`.

## MP4 showreel (`video/`)

`video/ustaz-designer-showreel.mp4` — 1920×1080, 30 fps, H.264 + AAC, ~119 seconds. It is rendered **deterministically** from the same HTML page (`?render=1`), and the soundtrack is synthesized in code (royalty-free).

To re-render after making changes:

```bash
cd trainer-profile
python3 -m http.server 8765 &                 # static server
node tools/render-video.js 30 video/frames.mp4  # needs Playwright + Chromium
python3 tools/generate_audio.py video/soundtrack.wav
ffmpeg -i video/frames.mp4 -i video/soundtrack.wav -c:v copy -c:a aac -b:a 192k -shortest video/ustaz-designer-showreel.mp4
```

## Files

```
trainer-profile/
  index.html          12 scenes + controls
  css/style.css       visual identity, animation, portrait mode, print mode
  js/config.js        contacts, logo, certificates, testimonials (edit here)
  js/main.js          navigation, autoplay, AI particles, audio, parallax, render mode
  assets/img/         photos cropped from the original posters
  assets/source/      original posters (reference)
  assets/fonts/       Orbitron, Sora, Space Grotesk (OFL)
  tools/              video render & audio generation scripts
  video/              MP4 showreel
```
