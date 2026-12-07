import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { ACCENT_PALETTES, FONT_FAMILY, TEXT_PRIMARY } from "../theme";
import { AccentColor, LayoutMode, SubBeatCue } from "../types";

interface KineticHeadlineProps {
  line1: string;
  line2: string;
  accentColor: AccentColor;
  isLandscape: boolean;
  durationFrames: number;
  layoutMode?: LayoutMode;
  subBeats?: SubBeatCue[];
}

/**
 * Rock-Solid Jitter-Free Kinetic Headline.
 * Uses critically-smooth cubic-bezier curves (zero spring ringing/overshoot), snaps to
 * `transform: none` after 16 frames (zero subpixel font re-hinting), uses GPU `scaleX`
 * for the accent bar (zero width layout reflow), and cleanly crossfades beat tags.
 */
export const KineticHeadline: React.FC<KineticHeadlineProps> = ({
  line1,
  line2,
  accentColor,
  isLandscape,
  durationFrames,
  subBeats = [],
}) => {
  const frame = useCurrentFrame();
  const palette = ACCENT_PALETTES[accentColor];

  const smoothOut = Easing.bezier(0.22, 1, 0.36, 1);

  const enter1 = interpolate(frame, [0, 14], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: smoothOut,
  });
  const enter2 = interpolate(frame, [4, 18], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: smoothOut,
  });
  const exitOpacity = interpolate(frame, [Math.max(1, durationFrames - 9), durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.4, 0, 0.2, 1),
  });

  const y1 = interpolate(enter1, [0, 1], [18, 0]);
  const y2 = interpolate(enter2, [0, 1], [20, 0]);

  // Active Word-Synced sub-beat label with zero-overshoot fade/slide in & out
  let activeIdx = -1;
  for (let i = 0; i < subBeats.length; i++) {
    if (frame >= subBeats[i].triggerFrame && subBeats[i].label) {
      activeIdx = i;
    }
  }
  const activeBeat = activeIdx >= 0 ? subBeats[activeIdx] : null;
  const nextBeat = activeIdx >= 0 && activeIdx + 1 < subBeats.length ? subBeats[activeIdx + 1] : null;

  const beatEnter = activeBeat
    ? interpolate(frame, [activeBeat.triggerFrame, activeBeat.triggerFrame + 12], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: smoothOut,
      })
    : 0;
  const beatExit =
    activeBeat && nextBeat
      ? interpolate(frame, [Math.max(activeBeat.triggerFrame + 12, nextBeat.triggerFrame - 6), nextBeat.triggerFrame], [1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 1;
  const beatAlpha = beatEnter * beatExit;
  const beatY = interpolate(beatEnter, [0, 1], [8, 0]);

  return (
    <div
      style={{
        position: "absolute",
        top: isLandscape ? 108 : 308,
        left: isLandscape ? 72 : 64,
        maxWidth: isLandscape ? "54%" : "76%",
        textAlign: "left",
        fontFamily: FONT_FAMILY,
        opacity: exitOpacity,
        zIndex: 25,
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
          transform: enter1 >= 1 ? "none" : `translate3d(0, ${y1.toFixed(2)}px, 0)`,
          WebkitFontSmoothing: "antialiased",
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
          textShadow: `0 0 24px ${palette.glow}`,
          opacity: enter2,
          transform: enter2 >= 1 ? "none" : `translate3d(0, ${y2.toFixed(2)}px, 0)`,
          WebkitFontSmoothing: "antialiased",
        }}
      >
        {line2}
      </div>

      {/* GPU scaleX glowing accent bar + smooth zero-overshoot Word-Synced beat tag */}
      <div style={{ display: "flex", alignItems: "center", gap: 14, marginTop: 14, minHeight: 40 }}>
        <div
          style={{
            height: 4,
            width: isLandscape ? 132 : 112,
            borderRadius: 4,
            background: `linear-gradient(90deg, ${palette.main}, transparent)`,
            boxShadow: `0 0 12px ${palette.glow}`,
            transformOrigin: "left center",
            transform: enter2 >= 1 ? "none" : `scaleX(${enter2.toFixed(4)})`,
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
              opacity: beatAlpha,
              transform: beatEnter >= 1 ? "none" : `translate3d(0, ${beatY.toFixed(2)}px, 0)`,
              WebkitFontSmoothing: "antialiased",
            }}
          >
            ● {activeBeat.label}
          </div>
        ) : null}
      </div>
    </div>
  );
};
