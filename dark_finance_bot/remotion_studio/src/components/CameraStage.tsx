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
 * Silky Jitter-Free Virtual Camera & Seamless Transitions.
 * Wraps ONLY the graphic artwork stage (never HTML headlines or backdrop), uses zero-overshoot
 * cubic-bezier entry/exit, GPU-composited transforms, and avoids ultra-slow subpixel crawling
 * that triggers Chromium font re-hinting jitter.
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

  // 1. Brisk, silky entry (16 frames = 0.53s smooth ease-out, settles cleanly to exact 0/1)
  const enterT = interpolate(frame, [0, 16], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });

  // 2. Smooth exit dissolve (last 10 frames = 0.33s)
  const exitT = interpolate(frame, [Math.max(1, durationFrames - 10), durationFrames], [0, 1], {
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

  // Seamless entry transition
  switch (transitionIn) {
    case "pan_left":
      tx += interpolate(enterT, [0, 1], [110, 0]);
      scale *= interpolate(enterT, [0, 1], [0.975, 1]);
      opacity = Math.min(opacity, interpolate(enterT, [0, 0.65], [0, 1], { extrapolateRight: "clamp" }));
      break;
    case "pan_up":
      ty += interpolate(enterT, [0, 1], [84, 0]);
      scale *= interpolate(enterT, [0, 1], [0.98, 1]);
      opacity = Math.min(opacity, interpolate(enterT, [0, 0.65], [0, 1], { extrapolateRight: "clamp" }));
      break;
    case "zoom_through":
      scale *= interpolate(enterT, [0, 1], [0.9, 1]);
      opacity = Math.min(opacity, interpolate(enterT, [0, 0.65], [0, 1], { extrapolateRight: "clamp" }));
      break;
    case "wipe_glow":
      wipePct = interpolate(enterT, [0, 1], [0, 100]);
      clipPath = wipePct < 99.6 ? `inset(0 ${100 - wipePct}% 0 0)` : undefined;
      showWipeBeam = wipePct > 1 && wipePct < 98.5;
      break;
    case "fade":
    default:
      opacity = Math.min(opacity, enterT);
      break;
  }

  // Smooth exit dissolve (no abrupt jump)
  opacity *= interpolate(exitT, [0, 1], [1, 0]);
  if (transitionIn === "pan_left") {
    tx += interpolate(exitT, [0, 1], [0, -36]);
  } else if (transitionIn === "pan_up") {
    ty += interpolate(exitT, [0, 1], [0, -24]);
  }

  // 3. Purposeful, crisp camera punch only on dramatic impact (eliminates 0.08px/frame crawling jitter!)
  if (cameraMotion === "dramatic_punch" && shakeFrame !== null && frame >= shakeFrame) {
    const punch = interpolate(frame - shakeFrame, [0, 9, 26], [0, 0.036, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.bezier(0.22, 1, 0.36, 1),
    });
    scale *= 1 + punch;
  }

  // 4. Crisp damped impact shake on crash/slice beat (12 frames)
  if (shakeFrame !== null && frame >= shakeFrame && frame <= shakeFrame + 12) {
    const rel = frame - shakeFrame;
    const damp = Math.exp(-rel * 0.28);
    tx += Math.sin(rel * 2.4) * 7 * damp;
    ty += Math.cos(rel * 2.9) * 4.5 * damp;
  }

  const isSettled = Math.abs(tx) < 0.01 && Math.abs(ty) < 0.01 && Math.abs(scale - 1) < 0.0005;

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
          transform: isSettled
            ? "none"
            : `translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0) scale(${scale.toFixed(4)})`,
          transformOrigin: "50% 50%",
          willChange: isSettled ? "auto" : "transform",
          backfaceVisibility: "hidden",
        }}
      >
        {children}
      </AbsoluteFill>

      {showWipeBeam ? (
        <div
          style={{
            position: "absolute",
            top: 0,
            bottom: 0,
            left: `${wipePct}%`,
            width: 6,
            transform: "translateX(-50%)",
            background: `linear-gradient(180deg, transparent 10%, ${pal.main} 48%, ${pal.soft} 52%, transparent 90%)`,
            boxShadow: `0 0 28px 6px ${pal.glow}`,
            pointerEvents: "none",
            zIndex: 40,
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};
