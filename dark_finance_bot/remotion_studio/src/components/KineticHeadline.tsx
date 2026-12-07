import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ACCENT_PALETTES, FONT_FAMILY, TEXT_PRIMARY } from "../theme";
import { AccentColor, LayoutMode, SubBeatCue } from "../types";

interface KineticHeadlineProps {
  line1: string;
  line2: string;
  accentColor: AccentColor;
  isLandscape: boolean;
  layoutMode?: LayoutMode;
  subBeats?: SubBeatCue[];
}

export const KineticHeadline: React.FC<KineticHeadlineProps> = ({
  line1,
  line2,
  accentColor,
  isLandscape,
  layoutMode = "classic",
  subBeats = [],
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const palette = ACCENT_PALETTES[accentColor];

  const enter1 = spring({
    frame,
    fps,
    config: { damping: 16, stiffness: 150, mass: 0.7 },
  });
  const enter2 = spring({
    frame: Math.max(0, frame - 4),
    fps,
    config: { damping: 16, stiffness: 145, mass: 0.75 },
  });

  const y1 = interpolate(enter1, [0, 1], [24, 0]);
  const y2 = interpolate(enter2, [0, 1], [28, 0]);
  const barWidth = interpolate(enter2, [0, 1], [0, isLandscape ? 132 : 112]);

  // Active Word-Synced sub-beat label (refreshes every 3-4.5s as narrator hits trigger words)
  let activeBeat: SubBeatCue | null = null;
  for (const sb of subBeats) {
    if (frame >= sb.triggerFrame && sb.label) {
      activeBeat = sb;
    }
  }
  const beatAge = activeBeat ? Math.max(0, frame - activeBeat.triggerFrame) : 0;
  const beatPop = activeBeat
    ? spring({ frame: beatAge, fps, config: { damping: 15, stiffness: 160, mass: 0.65 } })
    : 0;

  const isCentered = !isLandscape && (layoutMode === "macro_zoom" || layoutMode === "split_reveal");

  return (
    <div
      style={{
        position: "absolute",
        top: isLandscape ? 108 : 308,
        left: isLandscape ? 72 : 64,
        right: isLandscape ? undefined : isCentered ? 184 : undefined,
        maxWidth: isLandscape ? "54%" : "76%", // Strictly keeps >= 18% right TikTok icon rail clear
        textAlign: isCentered ? "left" : "left",
        fontFamily: FONT_FAMILY,
        zIndex: 20,
      }}
    >
      <div
        style={{
          fontSize: isLandscape ? 52 : 56,
          fontWeight: 900,
          lineHeight: 1.14,
          letterSpacing: "-0.015em",
          color: TEXT_PRIMARY,
          textTransform: "uppercase",
          opacity: enter1,
          transform: `translateY(${y1}px)`,
        }}
      >
        {line1}
      </div>

      <div
        style={{
          fontSize: isLandscape ? 54 : 58,
          fontWeight: 900,
          lineHeight: 1.14,
          letterSpacing: "-0.015em",
          color: palette.main,
          textTransform: "uppercase",
          marginTop: 4,
          textShadow: `0 0 28px ${palette.glow}`,
          opacity: enter2,
          transform: `translateY(${y2}px)`,
        }}
      >
        {line2}
      </div>

      {/* Minimalist glowing accent bar + Word-Synced live beat tag */}
      <div style={{ display: "flex", alignItems: "center", gap: 14, marginTop: 14 }}>
        <div
          style={{
            height: 4,
            width: barWidth,
            borderRadius: 4,
            background: `linear-gradient(90deg, ${palette.main}, transparent)`,
            boxShadow: `0 0 12px ${palette.glow}`,
            flexShrink: 0,
          }}
        />
        {activeBeat ? (
          <div
            style={{
              padding: "5px 15px",
              borderRadius: 999,
              background: palette.bgTint,
              border: `1.5px solid ${palette.border}`,
              color: palette.soft,
              fontSize: isLandscape ? 18 : 21,
              fontWeight: 700,
              letterSpacing: "0.02em",
              opacity: beatPop,
              transform: `translateY(${interpolate(beatPop, [0, 1], [10, 0])}px) scale(${interpolate(
                beatPop,
                [0, 1],
                [0.94, 1]
              )})`,
            }}
          >
            ● {activeBeat.label}
          </div>
        ) : null}
      </div>
    </div>
  );
};
