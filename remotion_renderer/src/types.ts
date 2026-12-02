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

export const editorialCategoryItemSchema = z.object({
  tag: z.string(),
  title: z.string(),
  subtitle: z.string().optional(),
  color: z.string().optional(),
  badge: z.string().optional(),
});

export const editorialCodeFlowSchema = z.object({
  modeBadge: z.string(),
  modeColor: z.string().optional(),
  metricBadge: z.string().optional(),
  metricStart: z.number().optional(),
  metricEnd: z.number().optional(),
  metricSuffix: z.string().optional(),
  inputLabel: z.string(),
  inputCode: z.array(z.string()),
  actorIcon: z.enum(["pencil", "gear", "cpu", "bolt"]).default("gear"),
  actorLabel: z.string(),
  outputLabel: z.string(),
  outputCode: z.array(z.string()),
});

export const editorialSplitVsSchema = z.object({
  topTitle: z.string(),
  topSubtitle: z.string().optional(),
  topMetric: z.string(),
  topAccent: z.string().optional(),
  bottomTitle: z.string(),
  bottomSubtitle: z.string().optional(),
  bottomMetric: z.string(),
  bottomAccent: z.string().optional(),
  vsLabel: z.string().optional(),
  bottomNote: z.string().optional(),
});

export const editorialFrameChartSchema = z.object({
  chartTitle: z.string().default("Frame time"),
  targetLabel: z.string().default("16 ms"),
  beforeLabel: z.string().optional(),
  afterLabel: z.string().optional(),
  beforePoints: z.array(z.number()).optional(),
  afterPoints: z.array(z.number()).optional(),
  mode: z.enum(["frame_time", "frame_skip", "ram_bar"]).default("frame_time"),
  skipLevels: z.array(z.string()).optional(),
  activeSkipIndex: z.number().optional(),
  ramBeforeLabel: z.string().optional(),
  ramAfterLabel: z.string().optional(),
  ramFreedPct: z.number().optional(),
});

export const editorialSettingsRowSchema = z.object({
  label: z.string(),
  description: z.string().optional(),
  enabled: z.boolean().default(false),
  animateToggle: z.boolean().default(false),
});

export const editorialSettingsUiSchema = z.object({
  panelTitle: z.string().default("Graphics · Advanced"),
  rows: z.array(editorialSettingsRowSchema),
  menuPath: z.string().optional(),
  stripHud: z.array(z.string()).optional(),
});

export const editorialCatchStampSchema = z.object({
  cardTitle: z.string(),
  cardSubtitle: z.string().optional(),
  stampText: z.string().default("NOT PLAYABLE YET"),
  caveats: z.array(z.string()).default([]),
});

export const editorialOutroSchema = z.object({
  line1: z.string(),
  line2: z.string(),
  ctaPill1: z.string().default("LƯU LẠI 🔖"),
  ctaPill2: z.string().default("COMMENT CHIP 💬"),
  closingPill: z.string().default("Hẹn gặp ở video tiếp theo 👋"),
  deviceFooter: z.string().optional(),
});

export const editorialPayloadSchema = z.object({
  headline: z.string().optional(),
  accentMetric: z.string().optional(),
  accentSublabel: z.string().optional(),
  accentColor: z.string().optional(),
  bottomCaption: z.string().optional(),
  categories: z.array(editorialCategoryItemSchema).optional(),
  codeFlow: editorialCodeFlowSchema.optional(),
  splitVs: editorialSplitVsSchema.optional(),
  frameChart: editorialFrameChartSchema.optional(),
  settingsUi: editorialSettingsUiSchema.optional(),
  catchStamp: editorialCatchStampSchema.optional(),
  outro: editorialOutroSchema.optional(),
});

export const coverPosterSchema = z.object({
  appBadge: z.string(),
  appIcon: z.string().optional(),
  headlineLine1: z.string(),
  headlineLine2: z.string(),
  headlineLine3: z.string().optional(),
  headlineAccentLine: z.number().default(2),
  ribbonText: z.string(),
  accentColor: z.string().default("#F59E0B"),
  proofTitle: z.string().optional(),
  proofLines: z.array(z.string()).optional(),
  proofTags: z.array(editorialCategoryItemSchema).optional(),
  releaseScreenshotFile: z.string().optional(),
});

export const cardStyleEnum = z.enum([
  // Classic styles (100% preserved)
  "hook_release",
  "comparison",
  "game_grid",
  "steps_guide",
  "comment_cta",
  // New @muaz_emulation Editorial Micro-Diagram styles
  "editorial_categories",
  "editorial_code_flow",
  "editorial_split_vs",
  "editorial_frame_chart",
  "editorial_settings_ui",
  "editorial_catch_stamp",
  "editorial_outro",
]);

export const sceneSchema = z.object({
  beatIndex: z.number(),
  label: z.string(),
  cardStyle: cardStyleEnum,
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
  editorial: editorialPayloadSchema.optional(),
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
  visualTheme: z.enum(["classic", "editorial"]).default("classic"),
  accentColor: z.string().optional(),
  topicPill: z.string().optional(),
  topicIcon: z.string().optional(),
  coverIntroFrames: z.number().optional(),
  coverPoster: coverPosterSchema.optional(),
  scenes: z.array(sceneSchema),
});

export type SubtitleCue = z.infer<typeof subtitleCueSchema>;
export type RevealCue = z.infer<typeof revealCueSchema>;
export type EditorialPayload = z.infer<typeof editorialPayloadSchema>;
export type CoverPosterProps = z.infer<typeof coverPosterSchema>;
export type SceneData = z.infer<typeof sceneSchema>;
export type EmulatorVideoProps = z.infer<typeof emulatorVideoSchema>;
