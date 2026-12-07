import React from "react";
import { AbsoluteFill } from "remotion";
import { ACCENT_PALETTES, FONT_FAMILY, TEXT_PRIMARY } from "../theme";
import { DarkFinanceProps } from "../types";
import { FontStyles } from "./FontStyles";
import { MinhMascot } from "./MinhMascot";
import { SceneVisuals } from "./SceneVisuals";
import { StarryBackdrop } from "./StarryBackdrop";

export const CoverPosterCard: React.FC<DarkFinanceProps> = (props) => {
  const { width, height, cover, brandLabel, episodeBadge } = props;
  const isLandscape = width > height;
  const pal = ACCENT_PALETTES[cover.accentColor];
  const inset = isLandscape ? 38 : 44;

  return (
    <AbsoluteFill style={{ fontFamily: FONT_FAMILY }}>
      <FontStyles />
      <StarryBackdrop
        accentColor={cover.accentColor}
        horizonRatio={isLandscape ? 0.80 : 0.78}
        width={width}
        height={height}
        showHorizon={true}
        showSpotlight={true}
      />

      {/* Signature Neon Quote-Border Rounded Frame */}
      <div
        style={{
          position: "absolute",
          inset,
          borderRadius: 36,
          border: `3px solid ${pal.border}`,
          boxShadow: `0 0 36px ${pal.glow}, inset 0 0 28px ${pal.bgTint}`,
          pointerEvents: "none",
          zIndex: 10,
        }}
      />

      {/* Top-right optional Brand + Safe Episode Badge (y ~ 7%, never overlaps TikTok bottom-left view count!) */}
      {(brandLabel && brandLabel.trim()) || (episodeBadge && episodeBadge.trim()) ? (
        <div
          style={{
            position: "absolute",
            top: inset + 34,
            right: inset + 42,
            display: "flex",
            flexDirection: "column",
            alignItems: "flex-end",
            gap: 10,
            zIndex: 20,
          }}
        >
          {brandLabel && brandLabel.trim() ? (
            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <svg width={26} height={26} viewBox="0 0 28 28">
                <rect x={2} y={2} width={24} height={24} rx={7} fill="#0B1120" stroke={pal.main} strokeWidth={2} />
                <path d="M7 19 L12 13 L16 16 L21 9" fill="none" stroke={pal.main} strokeWidth={2.5} strokeLinecap="round" />
              </svg>
              <span style={{ fontSize: isLandscape ? 24 : 26, fontWeight: 700, color: TEXT_PRIMARY, letterSpacing: "0.06em" }}>
                {brandLabel}
              </span>
            </div>
          ) : null}
          {episodeBadge && episodeBadge.trim() ? (
            <div
              style={{
                background: pal.main,
                color: "#060911",
                fontSize: 22,
                fontWeight: 900,
                padding: "6px 18px",
                borderRadius: 999,
                boxShadow: `0 0 20px ${pal.glow}`,
              }}
            >
              {episodeBadge}
            </div>
          ) : null}
        </div>
      ) : null}

      {/* Giant Quote Mark + 2-Line Contrast Hook Headline */}
      <div
        style={{
          position: "absolute",
          top: isLandscape ? 92 : 178,
          left: inset + 46,
          right: inset + 46,
          zIndex: 20,
        }}
      >
        <div style={{ display: "flex", alignItems: "flex-start", gap: 16 }}>
          <span
            style={{
              fontSize: isLandscape ? 112 : 124,
              fontWeight: 900,
              lineHeight: 0.72,
              color: pal.main,
              textShadow: `0 0 24px ${pal.glow}`,
              marginTop: 12,
            }}
          >
            “
          </span>
          <div>
            <div
              style={{
                fontSize: isLandscape ? 48 : 54,
                fontWeight: 700,
                lineHeight: 1.18,
                color: TEXT_PRIMARY,
              }}
            >
              {cover.line1}
            </div>
            <div
              style={{
                fontSize: isLandscape ? 60 : 64,
                fontWeight: 900,
                lineHeight: 1.15,
                color: pal.main,
                marginTop: 8,
                textShadow: `0 0 32px ${pal.glow}`,
              }}
            >
              {cover.line2}
            </div>
          </div>
        </div>
      </div>

      {/* Central Hero Metaphor + Mascot anchored cleanly on horizon */}
      <div
        style={{
          position: "absolute",
          left: inset + 26,
          right: inset + 26,
          top: isLandscape ? 270 : 480,
          bottom: Math.round(height * (isLandscape ? 0.19 : 0.22)),
          display: "flex",
          alignItems: "flex-end",
          justifyContent: "space-between",
          zIndex: 18,
        }}
      >
        <div style={{ marginLeft: isLandscape ? 60 : 6, flexShrink: 0 }}>
          <MinhMascot pose="point_up" accentColor={cover.accentColor} scale={isLandscape ? 1.32 : 1.34} />
        </div>
        <div style={{ flex: 1, display: "flex", justifyContent: "center", alignItems: "center", paddingBottom: 16 }}>
          <SceneVisuals
            visualType={cover.visualType}
            accentColor={cover.accentColor}
            calloutValue=""
            width={isLandscape ? 860 : 680}
            height={isLandscape ? 540 : 620}
            staticComplete={true}
          />
        </div>
      </div>

      {/* Bottom highlight badge centered safely ABOVE TikTok bottom-left view counter */}
      {cover.highlightBadge ? (
        <div
          style={{
            position: "absolute",
            left: "50%",
            bottom: isLandscape ? 66 : 196,
            transform: "translateX(-50%)",
            padding: "14px 36px",
            borderRadius: 16,
            background: "rgba(10, 17, 32, 0.94)",
            border: `2.5px solid ${pal.main}`,
            boxShadow: `0 0 28px ${pal.glow}`,
            fontSize: isLandscape ? 30 : 34,
            fontWeight: 900,
            color: pal.soft,
            letterSpacing: "0.05em",
            zIndex: 25,
          }}
        >
          {cover.highlightBadge}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
