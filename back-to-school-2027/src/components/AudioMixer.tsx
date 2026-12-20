import React from 'react';
import { Audio, staticFile } from 'remotion';

/** The mix itself is produced by pipeline/build_audio.py (voice clean-up, ambience, original score, ducking,
 *  -14 LUFS / -1 dBTP). Remotion only plays the finished stem in sync. */
export const AudioMixer: React.FC = () => <Audio src={staticFile('audio/mix.wav')} />;
