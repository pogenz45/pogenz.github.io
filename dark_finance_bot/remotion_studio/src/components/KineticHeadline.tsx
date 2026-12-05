import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ACCENT_PALETTES, FONT_FAMILY, TEXT_PRIMARY } from "../theme";
import { AccentColor } from "../types";

interface KineticHeadlineProps {
  line1: string;
  line2: string;
  accentColor: AccentColor;
  isLandscape: boolean;
}

export const KineticHeadline: React.FC<KineticHeadlineProps> = ({
  line1,
  line2,
  accentColor,
  isLandscape,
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
  const barWidth = interpolate(enter2, [0, 1], [0, isLandscape ? 120 : 104]);

  return (
    <div
      style={{
        position: "absolute",
        top: isLandscape ? 116 : 335, // ~17.5% height on 1920, well inside Safe Zone
        left: isLandscape ? 72 : 68,
        maxWidth: isLandscape ? "54%" : "76%", // Leaves >= 18% right margin clear for TikTok icons
        fontFamily: FONT_FAMILY,
        zIndex: 15,
      }}
    >
      <div
        style={{
          fontSize: isLandscape ? 54 : 60,
          fontWeight: 900,
          lineHeight: 1.15,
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
          fontSize: isLandscape ? 56 : 62,
          fontWeight: 900,
          lineHeight: 1.15,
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

      {/* Minimalist glowing accent bar */}
      <div
        style={{
          marginTop: 18,
          height: 4,
          width: barWidth,
          borderRadius: 4,
          background: `linear-gradient(90deg, ${palette.main}, transparent)`,
          boxShadow: `0 0 12px ${palette.glow}`,
        }}
      />
    </div>
  );
};
