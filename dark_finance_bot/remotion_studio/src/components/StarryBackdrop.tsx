import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ACCENT_PALETTES, CANVAS_BG_DEEP, CANVAS_BG_MID } from "../theme";
import { AccentColor } from "../types";

interface StarryBackdropProps {
  accentColor: AccentColor;
  horizonRatio: number; // e.g. 0.71 for 9:16, 0.78 for 16:9
  width: number;
  height: number;
  showHorizon?: boolean;
  showSpotlight?: boolean;
}

const STARS = Array.from({ length: 64 }, (_, i) => {
  // Deterministic pseudo-random star layout (zero flicker across renders)
  const x = ((i * 73.13 + 19.7) % 98) + 1;
  const y = ((i * 41.87 + 7.3) % 86) + 2;
  const r = i % 7 === 0 ? 2.4 : i % 3 === 0 ? 1.6 : 1.05;
  const phase = (i * 1.17) % (Math.PI * 2);
  const speed = 0.03 + (i % 5) * 0.012;
  return { x, y, r, phase, speed };
});

export const StarryBackdrop: React.FC<StarryBackdropProps> = ({
  accentColor,
  horizonRatio,
  width,
  height,
  showHorizon = true,
  showSpotlight = true,
}) => {
  const frame = useCurrentFrame();
  const palette = ACCENT_PALETTES[accentColor];
  const horizonY = Math.round(height * horizonRatio);
  const breathe = 0.88 + 0.12 * Math.sin(frame * 0.045);

  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse 85% 65% at 50% 35%, ${CANVAS_BG_MID} 0%, ${CANVAS_BG_DEEP} 72%, #03050A 100%)`,
        overflow: "hidden",
      }}
    >
      {/* Ambient top-center accent glow */}
      {showSpotlight && (
        <div
          style={{
            position: "absolute",
            left: "50%",
            top: `${Math.round(horizonRatio * 68)}%`,
            width: Math.round(width * 0.86),
            height: Math.round(height * 0.42),
            transform: "translate(-50%, -50%)",
            background: `radial-gradient(ellipse at center, ${palette.glow} 0%, rgba(6,9,17,0) 70%)`,
            opacity: 0.48 * breathe,
            pointerEvents: "none",
          }}
        />
      )}

      {/* Subtle architectural vertical spotlight cone */}
      {showSpotlight && (
        <svg
          width={width}
          height={height}
          style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
        >
          <defs>
            <linearGradient id="coneGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={palette.main} stopOpacity="0.09" />
              <stop offset="70%" stopColor={palette.main} stopOpacity="0.02" />
              <stop offset="100%" stopColor={palette.main} stopOpacity="0" />
            </linearGradient>
          </defs>
          <polygon
            points={`${width * 0.42},0 ${width * 0.58},0 ${width * 0.88},${horizonY} ${width * 0.12},${horizonY}`}
            fill="url(#coneGrad)"
            opacity={breathe}
          />
          {/* Procedural twinkling starfield */}
          {STARS.map((s, idx) => {
            const twinkle = 0.22 + 0.52 * (0.5 + 0.5 * Math.sin(frame * s.speed + s.phase));
            const driftY = ((s.y + frame * 0.008) % 88);
            return (
              <circle
                key={idx}
                cx={(s.x / 100) * width}
                cy={(driftY / 100) * height}
                r={s.r}
                fill={idx % 11 === 0 ? palette.soft : "#E2E8F0"}
                opacity={twinkle}
              />
            );
          })}

          {/* Crisp baseline horizon floor at y = 71% (keeps TikTok bottom 25% 100% clear) */}
          {showHorizon && (
            <>
              <line
                x1={Math.round(width * 0.06)}
                y1={horizonY}
                x2={Math.round(width * 0.94)}
                y2={horizonY}
                stroke="rgba(148, 163, 184, 0.28)"
                strokeWidth={1.6}
              />
              <line
                x1={Math.round(width * 0.2)}
                y1={horizonY}
                x2={Math.round(width * 0.8)}
                y2={horizonY}
                stroke={palette.main}
                strokeWidth={2}
                opacity={0.35 * breathe}
              />
              {/* Subtle dotted floor accent ticks */}
              <line
                x1={Math.round(width * 0.08)}
                y1={horizonY + 12}
                x2={Math.round(width * 0.92)}
                y2={horizonY + 12}
                stroke="rgba(148, 163, 184, 0.10)"
                strokeWidth={1}
                strokeDasharray="6 14"
              />
            </>
          )}
        </svg>
      )}
    </AbsoluteFill>
  );
};
