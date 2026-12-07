export type AccentColor = "amber" | "red" | "emerald" | "cyan" | "purple";

export type LayoutMode =
  | "classic"
  | "full_scene"
  | "mascot_in_world"
  | "split_reveal"
  | "macro_zoom"
  | "data_cinema";

export type CameraMotion =
  | "slow_zoom_in"
  | "slow_zoom_out"
  | "pan_left"
  | "pan_right"
  | "dramatic_punch"
  | "none";

export type TransitionIn = "pan_left" | "pan_up" | "zoom_through" | "wipe_glow" | "fade";

export type MascotPose =
  | "explain"
  | "point_up"
  | "think"
  | "shrug"
  | "hold_card"
  | "alert"
  | "lean_desk"
  | "hold_phone"
  | "compare"
  | "cta_invite";

export type VisualType =
  | "salary_vs_wealth"
  | "tax_shield"
  | "borrow_loop"
  | "vs_balance"
  | "asset_pyramid"
  | "vault_lock"
  | "bank_phone"
  | "cash_stack"
  | "checklist_audit"
  | "clock_alert"
  | "robot_economy"
  | "poll_cta";

export interface SubBeatCue {
  triggerFrame: number;
  action: string;
  label: string;
}

export interface CoverProps {
  line1: string;
  line2: string;
  visualType: VisualType;
  highlightBadge: string;
  accentColor: AccentColor;
}

export interface SceneItem {
  id: string;
  headlineLine1: string;
  headlineLine2: string;
  accentColor: AccentColor;
  visualType: VisualType;
  mascotPose: MascotPose;
  mascotSide: "left" | "right";
  calloutValue: string;
  calloutSub: string;
  startFrame: number;
  durationFrames: number;
  layoutMode?: LayoutMode;
  cameraMotion?: CameraMotion;
  transitionIn?: TransitionIn;
  customSceneKey?: string;
  subBeats?: SubBeatCue[];
  voiceEnvelope?: number[];
}

export interface DarkFinanceProps {
  episodeId: string;
  title: string;
  aspectRatio: "9:16" | "16:9";
  width: number;
  height: number;
  fps: number;
  totalFrames: number;
  coverFlashFrames: number;
  accentColor: AccentColor;
  sourceLabel: string;
  brandLabel: string;
  episodeBadge: string;
  audioFile: string;
  cover: CoverProps;
  scenes: SceneItem[];
}
