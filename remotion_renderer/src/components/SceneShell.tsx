import React from "react";
import { AbsoluteFill, Audio, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { SceneData } from "../types";
import { SafeSubtitleBox } from "./SafeSubtitleBox";
import { TwoTierBanner } from "./TwoTierBanner";

export const Reveal: React.FC<{
  delay: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
  immediate?: boolean;
}> = ({ delay, children, style, immediate = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = immediate ? 1 : spring({ frame: Math.max(0, frame - delay), fps, config: { damping: 18, stiffness: 150 } });
  const active = immediate || frame >= delay;
  return (
    <div
      style={{
        ...style,
        opacity: active ? p : 0,
        transform: `translateY(${active ? (1 - p) * 28 : 28}px) scale(${active ? 0.96 + 0.04 * p : 0.96})`,
      }}
    >
      {children}
    </div>
  );
};

interface SceneShellProps {
  scene: SceneData;
  sceneIndex: number;
  totalScenes: number;
  sourceDisplay: string;
  children: React.ReactNode;
}

export const SceneShell: React.FC<SceneShellProps> = ({
  scene,
  sceneIndex,
  totalScenes,
  sourceDisplay,
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const isFirst = sceneIndex === 0;
  const enter = isFirst ? 1 : spring({ frame, fps, config: { damping: 20, stiffness: 150 } });
  const exitOpacity = interpolate(frame, [scene.durationInFrames - 6, scene.durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const redFlashOpacity = scene.redFlash
    ? interpolate(frame, [0, 3, 9], [0, 0.34, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
    : 0;

  return (
    <AbsoluteFill style={{ opacity: exitOpacity }}>
      <Audio src={staticFile(scene.audioFile)} />

      {scene.showBanner ? (
        <TwoTierBanner topText={scene.bannerTop} bottomText={scene.bannerBottom} animateIn={!isFirst} />
      ) : null}

      {/* Main visual stage strictly inside x=[52..884], y=[466..1030] -> 18.1%+ right margin */}
      <div
        style={{
          position: "absolute",
          top: scene.showBanner ? 468 : 370,
          left: 52,
          right: 196,
          height: scene.showBanner ? 560 : 640,
          opacity: enter,
          transform: `translateY(${(1 - enter) * 26}px)`,
          display: "flex",
          flexDirection: "column",
        }}
      >
        {children}
      </div>

      <SafeSubtitleBox cues={scene.cues} fallbackText={scene.narration} speechFrames={scene.speechFrames} />

      {/* Progress pills + verified source badge strictly above bottom 25% UI zone (y = 1236..1360) */}
      <div
        style={{
          position: "absolute",
          top: 1238,
          left: 52,
          right: 196,
          display: "flex",
          flexDirection: "column",
          gap: 12,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <div style={{ display: "flex", gap: 14 }}>
            {Array.from({ length: totalScenes }, (_, idx) => {
              const active = idx === sceneIndex;
              const done = idx < sceneIndex;
              return (
                <div
                  key={idx}
                  style={{
                    width: active ? 66 : 48,
                    height: 36,
                    borderRadius: 11,
                    background: active
                      ? "linear-gradient(135deg, #EF4444, #DC2626)"
                      : done
                        ? "#10B981"
                        : "rgba(30, 41, 59, 0.9)",
                    color: "#FFFFFF",
                    fontSize: 20,
                    fontWeight: 800,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    boxShadow: active ? "0 4px 16px rgba(239, 68, 68, 0.5)" : "none",
                  }}
                >
                  {idx + 1}
                </div>
              );
            })}
          </div>
          <div style={{ fontSize: 20, fontWeight: 700, color: "#94A3B8", letterSpacing: 2 }}>
            0{sceneIndex + 1} / 0{totalScenes}
          </div>
        </div>

        <div
          style={{
            fontSize: 18,
            fontWeight: 600,
            color: "#CBD5E1",
            whiteSpace: "nowrap",
            overflow: "hidden",
            textOverflow: "ellipsis",
          }}
        >
          Nguồn xác minh: {sourceDisplay}
        </div>
      </div>

      {/* Pattern Interrupt Red Flash Overlay [R-04] */}
      {redFlashOpacity > 0 ? (
        <AbsoluteFill style={{ background: `rgba(220, 38, 38, ${redFlashOpacity})`, pointerEvents: "none" }} />
      ) : null}
    </AbsoluteFill>
  );
};
