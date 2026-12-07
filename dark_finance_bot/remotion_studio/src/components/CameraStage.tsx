import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { ACCENT_PALETTES } from "../theme";
import { AccentColor, CameraMotion, TransitionIn } from "../types";

interface CameraStageProps {
  durationFrames: number;
  cameraMotion: CameraMotion;
  transitionIn: TransitionIn;
  accentColor: AccentColor;
  shakeFrame?: number | null;
  children: React.ReactNode;
}

/**
 * Virtual Camera Rig + Seamless Motion-Graphics Transitions (Pan-Follow, Zoom-Through,
 * Luminous Wipe-Glow, Bezier Camera Push/Drift, and Impact Micro-Shake).
 */
export const CameraStage: React.FC<CameraStageProps> = ({
  durationFrames,
  cameraMotion,
  transitionIn,
  accentColor,
  shakeFrame = null,
  children,
}) => {
  const frame = useCurrentFrame();
  const pal = ACCENT_PALETTES[accentColor];
  const progress = Math.min(1, Math.max(0, frame / Math.max(1, durationFrames)));

  // 1. Entry transition (14 frames = 0.47s silky cubic-bezier)
  const enterT = interpolate(frame, [0, 14], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });

  // 2. Exit transition (last 9 frames = 0.30s smooth glide-out)
  const exitT = interpolate(frame, [Math.max(1, durationFrames - 9), durationFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.4, 0, 0.2, 1),
  });

  let tx = 0;
  let ty = 0;
  let scale = 1;
  let opacity = 1;
  let clipPath: string | undefined = undefined;
  let showWipeBeam = false;
  let wipePct = 100;

  // Apply seamless entry transition
  switch (transitionIn) {
    case "pan_left":
      tx += interpolate(enterT, [0, 1], [150, 0]);
      scale *= interpolate(enterT, [0, 1], [0.965, 1]);
      opacity = Math.min(opacity, interpolate(enterT, [0, 0.6], [0, 1], { extrapolateRight: "clamp" }));
      break;
    case "pan_up":
      ty += interpolate(enterT, [0, 1], [115, 0]);
      scale *= interpolate(enterT, [0, 1], [0.97, 1]);
      opacity = Math.min(opacity, interpolate(enterT, [0, 0.65], [0, 1], { extrapolateRight: "clamp" }));
      break;
    case "zoom_through":
      scale *= interpolate(enterT, [0, 1], [0.85, 1]);
      opacity = Math.min(opacity, interpolate(enterT, [0, 0.65], [0, 1], { extrapolateRight: "clamp" }));
      break;
    case "wipe_glow":
      wipePct = interpolate(enterT, [0, 1], [0, 100]);
      clipPath = wipePct < 99.5 ? `inset(0 ${100 - wipePct}% 0 0)` : undefined;
      showWipeBeam = wipePct > 1 && wipePct < 98.5;
      break;
    case "fade":
    default:
      opacity = Math.min(opacity, enterT);
      break;
  }

  // Apply gentle seamless exit motion
  opacity *= interpolate(exitT, [0, 1], [1, 0.14]);
  if (transitionIn === "pan_left") {
    tx += interpolate(exitT, [0, 1], [0, -64]);
  } else if (transitionIn === "zoom_through") {
    scale *= interpolate(exitT, [0, 1], [1, 1.045]);
  }

  // 3. Continuous Virtual Camera motion throughout the scene
  const smoothP = Easing.inOut(Easing.sin)(progress);
  switch (cameraMotion) {
    case "slow_zoom_in":
      scale *= interpolate(smoothP, [0, 1], [1.0, 1.055]);
      break;
    case "slow_zoom_out":
      scale *= interpolate(smoothP, [0, 1], [1.055, 1.0]);
      break;
    case "pan_left":
      tx += interpolate(smoothP, [0, 1], [16, -18]);
      scale *= 1.03;
      break;
    case "pan_right":
      tx += interpolate(smoothP, [0, 1], [-18, 16]);
      scale *= 1.03;
      break;
    case "dramatic_punch": {
      const baseZoom = interpolate(smoothP, [0, 1], [1.0, 1.045]);
      const punch =
        shakeFrame !== null && frame >= shakeFrame
          ? interpolate(frame - shakeFrame, [0, 8, 26], [0, 0.042, 0.02], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            })
          : 0;
      scale *= baseZoom + punch;
      break;
    }
    case "none":
    default:
      break;
  }

  // 4. Impact Micro-Shake on crash/twist sub-beat (14 frames damped)
  if (shakeFrame !== null && frame >= shakeFrame && frame <= shakeFrame + 16) {
    const rel = frame - shakeFrame;
    const damp = Math.exp(-rel * 0.22);
    tx += Math.sin(rel * 2.7) * 9 * damp;
    ty += Math.cos(rel * 3.3) * 6 * damp;
  }

  return (
    <AbsoluteFill
      style={{
        opacity,
        clipPath,
        overflow: "hidden",
      }}
    >
      <AbsoluteFill
        style={{
          transform: `translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0) scale(${scale.toFixed(4)})`,
          transformOrigin: "50% 48%",
        }}
      >
        {children}
      </AbsoluteFill>

      {/* Luminous sweep edge during wipe_glow transition */}
      {showWipeBeam ? (
        <div
          style={{
            position: "absolute",
            top: 0,
            bottom: 0,
            left: `${wipePct}%`,
            width: 8,
            transform: "translateX(-50%)",
            background: `linear-gradient(180deg, transparent 5%, ${pal.main} 45%, ${pal.soft} 55%, transparent 95%)`,
            boxShadow: `0 0 36px 8px ${pal.glow}`,
            pointerEvents: "none",
            zIndex: 40,
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};
