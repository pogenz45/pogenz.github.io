import React from "react";
import { ACCENT_PALETTES, FONT_FAMILY, TEXT_MUTED, TEXT_PRIMARY } from "../theme";
import { AccentColor } from "../types";

interface TopHeaderProps {
  sourceLabel: string;
  brandLabel: string;
  episodeBadge: string;
  accentColor: AccentColor;
  isLandscape: boolean;
}

export const TopHeader: React.FC<TopHeaderProps> = ({
  sourceLabel,
  brandLabel,
  episodeBadge,
  accentColor,
  isLandscape,
}) => {
  const palette = ACCENT_PALETTES[accentColor];
  const topOffset = isLandscape ? 42 : 178; // Safe below TikTok top status bar (~150px)
  const padX = isLandscape ? 72 : 68;

  const hasSource = Boolean(sourceLabel && sourceLabel.trim());
  const hasBrand = Boolean(brandLabel && brandLabel.trim());
  const hasBadge = Boolean(episodeBadge && episodeBadge.trim());
  if (!hasSource && !hasBrand && !hasBadge) {
    return null;
  }

  return (
    <div
      style={{
        position: "absolute",
        top: topOffset,
        left: padX,
        right: padX,
        display: "flex",
        justifyContent: "space-between",
        alignItems: "flex-start",
        fontFamily: FONT_FAMILY,
        zIndex: 20,
      }}
    >
      {/* Top-Left optional disclaimer / source */}
      <div
        style={{
          fontSize: isLandscape ? 20 : 23,
          fontWeight: 400,
          color: TEXT_MUTED,
          letterSpacing: "0.01em",
          paddingTop: 6,
        }}
      >
        {hasSource ? sourceLabel : ""}
      </div>

      {/* Top-Right optional brand mark + episode badge (safe from bottom-left TikTok views!) */}
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "flex-end",
          gap: 10,
        }}
      >
        {hasBrand ? (
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 10,
            }}
          >
            <svg width={26} height={26} viewBox="0 0 28 28">
              <rect
                x={2}
                y={2}
                width={24}
                height={24}
                rx={7}
                fill="rgba(15, 23, 42, 0.9)"
                stroke={palette.main}
                strokeWidth={2}
              />
              <path
                d="M7 19 L12 13 L16 16 L21 9"
                fill="none"
                stroke={palette.main}
                strokeWidth={2.4}
                strokeLinecap="round"
                strokeLinejoin="round"
              />
              <circle cx={21} cy={9} r={2.2} fill={palette.soft} />
            </svg>
            <span
              style={{
                fontSize: isLandscape ? 22 : 25,
                fontWeight: 700,
                color: TEXT_PRIMARY,
                letterSpacing: "0.06em",
                opacity: 0.92,
              }}
            >
              {brandLabel}
            </span>
          </div>
        ) : null}

        {hasBadge ? (
          <div
            style={{
              fontSize: isLandscape ? 18 : 20,
              fontWeight: 900,
              color: "#060911",
              background: palette.main,
              padding: "5px 16px",
              borderRadius: 999,
              letterSpacing: "0.06em",
              boxShadow: `0 0 18px ${palette.glow}`,
            }}
          >
            {episodeBadge}
          </div>
        ) : null}
      </div>
    </div>
  );
};
