export type AccentColor = "amber" | "red" | "emerald" | "cyan" | "purple";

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
