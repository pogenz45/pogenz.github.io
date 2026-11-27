import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";

interface TwoTierBannerProps {
  topText: string;
  bottomText: string;
  animateIn: boolean;
}

/**
 * Rule [R-03] & [R-05]: 2-Tier Contrast Banner (White uppercase top pill + Deep Red bottom pill)
 * Positioned strictly in y = 13.5% - 23.5% (260px - 450px) clear of TikTok top nav.
 */
export const TwoTierBanner: React.FC<TwoTierBannerProps> = ({ topText, bottomText, animateIn }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const scale = animateIn ? spring({ frame, fps, config: { damping: 18, stiffness: 180 } }) : 1;

  if (!topText && !bottomText) return null;

  return (
    <div
      style={{
        position: "absolute",
        top: 252,
        left: 52,
        right: 110,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        gap: 10,
        transform: `scale(${0.92 + 0.08 * scale}) translateY(${(1 - scale) * -18}px)`,
        opacity: animateIn ? Math.min(1, scale * 1.4) : 1,
      }}
    >
      {topText ? (
        <div
          style={{
            background: "#FFFFFF",
            color: "#0B1120",
            fontWeight: 900,
            fontSize: 38,
            letterSpacing: 0.5,
            lineHeight: 1.12,
            padding: "14px 34px",
            borderRadius: 18,
            boxShadow: "0 10px 28px rgba(0, 0, 0, 0.45)",
            textTransform: "uppercase",
            textAlign: "center",
            maxWidth: "100%",
          }}
        >
          {topText}
        </div>
      ) : null}
      {bottomText ? (
        <div
          style={{
            background: "linear-gradient(135deg, #E11D2E 0%, #B91C1C 100%)",
            color: "#FFFFFF",
            fontWeight: 800,
            fontSize: 30,
            lineHeight: 1.2,
            padding: "12px 28px",
            borderRadius: 16,
            boxShadow: "0 10px 26px rgba(220, 38, 38, 0.42)",
            textAlign: "center",
            maxWidth: "100%",
          }}
        >
          {bottomText}
        </div>
      ) : null}
    </div>
  );
};
