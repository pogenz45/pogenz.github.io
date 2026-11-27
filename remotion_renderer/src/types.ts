import { z } from "zod";

export const subtitleCueSchema = z.object({
  startFrame: z.number(),
  endFrame: z.number(),
  text: z.string(),
});

export const revealCueSchema = z.object({
  ratio: z.number(),
  sound: z.enum(["mallet", "pop", "tick", "ding", "chime"]),
});

export const sceneSchema = z.object({
  beatIndex: z.number(),
  label: z.string(),
  cardStyle: z.enum(["hook_release", "comparison", "game_grid", "steps_guide", "comment_cta"]),
  bannerTop: z.string(),
  bannerBottom: z.string(),
  showBanner: z.boolean(),
  cardTitle: z.string(),
  cardSubtitle: z.string(),
  calloutBadge: z.string(),
  bullets: z.array(z.string()),
  highlightIndex: z.number(),
  redFlash: z.boolean(),
  narration: z.string(),
  audioFile: z.string(),
  speechFrames: z.number(),
  durationInFrames: z.number(),
  cues: z.array(subtitleCueSchema),
  reveals: z.array(revealCueSchema),
});

export const emulatorVideoSchema = z.object({
  uid: z.string(),
  channelName: z.string(),
  sourceName: z.string(),
  version: z.string(),
  sourceUrl: z.string(),
  sourceDisplay: z.string(),
  fps: z.number().default(30),
  totalDurationInFrames: z.number(),
  ownerAvatarFile: z.string().optional(),
  releaseScreenshotFile: z.string().optional(),
  scenes: z.array(sceneSchema),
});

export type SubtitleCue = z.infer<typeof subtitleCueSchema>;
export type RevealCue = z.infer<typeof revealCueSchema>;
export type SceneData = z.infer<typeof sceneSchema>;
export type EmulatorVideoProps = z.infer<typeof emulatorVideoSchema>;
