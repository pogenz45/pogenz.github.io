import { AccentColor } from "./types";

export interface AccentPalette {
  main: string;
  soft: string;
  glow: string;
  border: string;
  bgTint: string;
}

export const ACCENT_PALETTES: Record<AccentColor, AccentPalette> = {
  amber: {
    main: "#F59E0B",
    soft: "#FCD34D",
    glow: "rgba(245, 158, 11, 0.32)",
    border: "rgba(245, 158, 11, 0.72)",
    bgTint: "rgba(245, 158, 11, 0.12)",
  },
  red: {
    main: "#FF4D5A",
    soft: "#FDA4AF",
    glow: "rgba(255, 77, 90, 0.34)",
    border: "rgba(255, 77, 90, 0.75)",
    bgTint: "rgba(255, 77, 90, 0.12)",
  },
  emerald: {
    main: "#10B981",
    soft: "#6EE7B7",
    glow: "rgba(16, 185, 129, 0.32)",
    border: "rgba(16, 185, 129, 0.72)",
    bgTint: "rgba(16, 185, 129, 0.12)",
  },
  cyan: {
    main: "#06B6D4",
    soft: "#67E8F9",
    glow: "rgba(6, 182, 212, 0.32)",
    border: "rgba(6, 182, 212, 0.72)",
    bgTint: "rgba(6, 182, 212, 0.12)",
  },
  purple: {
    main: "#A855F7",
    soft: "#D8B4FE",
    glow: "rgba(168, 85, 247, 0.32)",
    border: "rgba(168, 85, 247, 0.72)",
    bgTint: "rgba(168, 85, 247, 0.12)",
  },
};

export const CANVAS_BG_DEEP = "#060911";
export const CANVAS_BG_MID = "#0B1120";
export const LINE_STROKE = "#CBD5E1";
export const LINE_MUTED = "rgba(148, 163, 184, 0.36)";
export const TEXT_PRIMARY = "#F8FAFC";
export const TEXT_MUTED = "rgba(148, 163, 184, 0.78)";
export const FONT_FAMILY = "'BeVietnamPro', 'Segoe UI', system-ui, sans-serif";
