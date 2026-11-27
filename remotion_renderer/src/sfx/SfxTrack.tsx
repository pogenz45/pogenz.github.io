import React from "react";
import { Audio, Sequence, staticFile } from "remotion";

export const SFX = {
  mallet: { src: "sfx/transition/mallet.wav", volume: 0.38 },
  pop: { src: "sfx/transition/pop.wav", volume: 0.32 },
  tick: { src: "sfx/emphasis/tick.wav", volume: 0.28 },
  ding: { src: "sfx/emphasis/ding.wav", volume: 0.34 },
  chime: { src: "sfx/outro/chime.wav", volume: 0.38 },
} as const;

export type SfxName = keyof typeof SFX;
export type SfxCue = { frame: number; sound: SfxName };

const FPS = 30;
const MIN_GAP_FRAMES = Math.round(0.4 * FPS);
const REPEAT_VOLUME = 0.65;
const LONGEST_SOUND_FRAMES = 36;

export const planSfx = (cues: SfxCue[]) => {
  const planned: (SfxCue & { volume: number })[] = [];
  for (const cue of [...cues].sort((a, b) => a.frame - b.frame)) {
    const last = planned[planned.length - 1];
    if (last && cue.frame - last.frame < MIN_GAP_FRAMES) continue;
    const repeated = last?.sound === cue.sound;
    planned.push({ ...cue, volume: SFX[cue.sound].volume * (repeated ? REPEAT_VOLUME : 1) });
  }
  return planned;
};

export const SfxTrack: React.FC<{ cues: SfxCue[] }> = ({ cues }) => (
  <>
    {planSfx(cues).map((cue) => (
      <Sequence key={`${cue.frame}-${cue.sound}`} from={cue.frame} durationInFrames={LONGEST_SOUND_FRAMES}>
        <Audio src={staticFile(SFX[cue.sound].src)} volume={() => cue.volume} />
      </Sequence>
    ))}
  </>
);
