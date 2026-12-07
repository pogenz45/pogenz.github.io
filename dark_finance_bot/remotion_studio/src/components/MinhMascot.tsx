import React from "react";
import { useCurrentFrame } from "remotion";
import { ACCENT_PALETTES } from "../theme";
import { AccentColor, MascotPose } from "../types";

interface MinhMascotProps {
  pose: MascotPose;
  accentColor: AccentColor;
  scale?: number;
  flipX?: boolean;
  voiceLevel?: number; // 0..1 smoothed audio RMS amplitude for live gestures
  cropDesk?: boolean;  // waist-up mode when seated/leaning behind an in-world desk
}

/**
 * Upgraded v2 Audio-Reactive Jointed Mascot Rig ("Minh Dòng Tiền").
 * Smooth head tilt, voice-driven gesturing arm pivots, subtle mouth activity,
 * natural blinks, and optional behind-desk waist-up framing.
 */
export const MinhMascot: React.FC<MinhMascotProps> = ({
  pose,
  accentColor,
  scale = 1,
  flipX = false,
  voiceLevel = 0,
  cropDesk = false,
}) => {
  const frame = useCurrentFrame();
  const palette = ACCENT_PALETTES[accentColor];

  // Calm executive breathing + smoothly low-pass-filtered voice gestures (zero twitch!)
  const v = Math.min(1, Math.max(0, voiceLevel));
  const breathY = Math.sin(frame * 0.045) * 1.5;
  const headTilt = Math.sin(frame * 0.042) * 1.1 + Math.sin(frame * 0.095) * v * 1.6;
  const rightArmRot = Math.sin(frame * 0.095) * (1.2 + v * 4.2);
  const leftArmRot = -Math.sin(frame * 0.08 + 0.8) * (0.8 + v * 2.4);

  // Natural blink every ~4.2 seconds (6-frame smooth closed blink)
  const blinkPhase = frame % 126;
  const isBlinking = blinkPhase >= 121 && blinkPhase <= 124;
  // Smooth continuous mouth openness (zero 10Hz binary strobe)
  const talkWave = 0.5 + 0.5 * Math.sin(frame * 0.26);
  const mouthOpen = v > 0.22 ? Math.min(1, (v - 0.22) * 1.6) * talkWave : 0;

  // Arm path coordinates based on 10 distinct poses
  let leftArm = "M76 122 L54 168 L62 198";
  let rightArm = "M124 122 L148 168 L142 198";
  let propElement: React.ReactNode = null;
  let mouthPath = "M93 84 Q100 89 107 84";
  let browOffset = 0;

  switch (pose) {
    case "explain":
      leftArm = "M76 122 L52 164 L64 192";
      rightArm = "M124 122 L154 148 L176 134";
      break;
    case "point_up":
      leftArm = "M76 122 L56 168 L64 196";
      rightArm = "M124 122 L152 112 L166 76";
      break;
    case "think":
      leftArm = "M76 122 L62 164 L88 158";
      rightArm = "M124 122 L134 114 L110 94";
      mouthPath = "M94 86 L106 85";
      browOffset = -1.5;
      break;
    case "shrug":
      leftArm = "M76 122 L44 134 L34 114";
      rightArm = "M124 122 L156 134 L166 114";
      mouthPath = "M94 87 Q100 83 106 87";
      browOffset = -2;
      break;
    case "hold_card":
      leftArm = "M76 122 L58 156 L80 156";
      rightArm = "M124 122 L142 156 L120 156";
      propElement = (
        <g transform="translate(124, 130)">
          <rect
            x={0}
            y={0}
            width={52}
            height={38}
            rx={6}
            fill="#0F172A"
            stroke={palette.main}
            strokeWidth={2.2}
          />
          <line x1={10} y1={14} x2={42} y2={14} stroke="#CBD5E1" strokeWidth={2.2} strokeLinecap="round" />
          <line x1={10} y1={24} x2={30} y2={24} stroke={palette.main} strokeWidth={2.2} strokeLinecap="round" />
        </g>
      );
      break;
    case "alert":
      leftArm = "M76 122 L48 148 L42 118";
      rightArm = "M124 122 L156 136 L168 106";
      mouthPath = "M94 88 Q100 84 106 88";
      browOffset = 2;
      propElement = (
        <g transform="translate(154, 62)">
          <circle cx={14} cy={14} r={14} fill={palette.bgTint} stroke={palette.main} strokeWidth={2} />
          <line x1={14} y1={7} x2={14} y2={16} stroke={palette.main} strokeWidth={2.8} strokeLinecap="round" />
          <circle cx={14} cy={21} r={1.8} fill={palette.main} />
        </g>
      );
      break;
    case "lean_desk":
      leftArm = "M76 122 L52 156 L72 178";
      rightArm = "M124 122 L150 156 L132 178";
      break;
    case "hold_phone":
      leftArm = "M76 122 L56 168 L64 196";
      rightArm = "M124 122 L146 152 L162 138";
      propElement = (
        <g transform="translate(154, 108)">
          <rect
            x={0}
            y={0}
            width={24}
            height={40}
            rx={5}
            fill="#0F172A"
            stroke={palette.main}
            strokeWidth={2.2}
          />
          <rect x={4} y={6} width={16} height={24} rx={2} fill={palette.bgTint} />
          <circle cx={12} cy={35} r={1.6} fill="#94A3B8" />
        </g>
      );
      break;
    case "compare":
      leftArm = "M76 122 L42 150 L28 138";
      rightArm = "M124 122 L158 150 L172 138";
      break;
    case "cta_invite":
      leftArm = "M76 122 L56 168 L66 194";
      rightArm = "M124 122 L158 144 L182 140";
      mouthPath = "M91 83 Q100 91 109 83";
      break;
  }

  const vbHeight = cropDesk ? 205 : 320;

  return (
    <svg
      width={Math.round(210 * scale)}
      height={Math.round(vbHeight * scale)}
      viewBox={`0 0 210 ${vbHeight}`}
      style={{
        overflow: "visible",
        transform: flipX ? "scaleX(-1)" : undefined,
      }}
    >
      {/* Floor contact shadow (full-body mode only) */}
      {!cropDesk ? <ellipse cx={100} cy={312} rx={44} ry={6} fill="rgba(0,0,0,0.55)" /> : null}

      <g transform={`translate(0, ${breathY.toFixed(2)})`}>
        {!cropDesk ? (
          <>
            {/* Legs & minimalist sneakers */}
            <path d="M84 212 L80 296" stroke="#1E293B" strokeWidth={18} strokeLinecap="round" />
            <path d="M116 212 L120 296" stroke="#1E293B" strokeWidth={18} strokeLinecap="round" />
            <path d="M84 212 L80 296" stroke="#334155" strokeWidth={1.6} strokeLinecap="round" />
            <path d="M116 212 L120 296" stroke="#334155" strokeWidth={1.6} strokeLinecap="round" />

            {/* Sneakers */}
            <path d="M68 298 L91 298 L93 309 L64 309 Q64 298 68 298 Z" fill="#E2E8F0" />
            <path d="M109 298 L134 298 Q138 298 138 309 L109 309 Z" fill="#E2E8F0" />
            <line x1={64} y1={309} x2={93} y2={309} stroke={palette.main} strokeWidth={2.5} />
            <line x1={109} y1={309} x2={138} y2={309} stroke={palette.main} strokeWidth={2.5} />
          </>
        ) : null}

        {/* Jointed Left Arm pivoting at shoulder (76, 122) */}
        <g transform={`rotate(${leftArmRot.toFixed(2)} 76 122)`}>
          <path d={leftArm} fill="none" stroke="#1E293B" strokeWidth={15} strokeLinecap="round" strokeLinejoin="round" />
          <path d={leftArm} fill="none" stroke="#475569" strokeWidth={1.6} strokeLinecap="round" strokeLinejoin="round" />
        </g>

        {/* Jointed Right Arm pivoting at shoulder (124, 122) */}
        <g transform={`rotate(${rightArmRot.toFixed(2)} 124 122)`}>
          <path d={rightArm} fill="none" stroke="#1E293B" strokeWidth={15} strokeLinecap="round" strokeLinejoin="round" />
          <path d={rightArm} fill="none" stroke="#475569" strokeWidth={1.6} strokeLinecap="round" strokeLinejoin="round" />
          {propElement}
        </g>

        {/* Torso — Dark slate blazer over charcoal turtleneck */}
        <path
          d="M72 114 Q100 106 128 114 L134 214 Q100 220 66 214 Z"
          fill="#1E293B"
          stroke="#475569"
          strokeWidth={1.8}
        />
        <polygon points="88,112 112,112 100,176" fill="#0B1120" />
        <path d="M88 112 L78 138 L100 176" fill="none" stroke="#64748B" strokeWidth={1.8} />
        <path d="M112 112 L122 138 L100 176" fill="none" stroke="#64748B" strokeWidth={1.8} />
        {/* Signature minimalist gold growth-curve lapel pin */}
        <path
          d="M114 140 L118 136 L121 138 L125 132"
          fill="none"
          stroke={palette.main}
          strokeWidth={2.2}
          strokeLinecap="round"
        />

        {/* Turtleneck collar & neck */}
        <rect x={90} y={96} width={20} height={18} rx={6} fill="#0F172A" stroke="#334155" strokeWidth={1.4} />
        <rect x={92} y={89} width={16} height={12} rx={5} fill="#F1C7A8" />

        {/* Jointed Head pivoting gently at neck (100, 96) */}
        <g transform={`rotate(${headTilt.toFixed(2)} 100 96)`}>
          <ellipse cx={100} cy={66} rx={27} ry={30} fill="#F3CBAF" stroke="#1E293B" strokeWidth={1.5} />

          {/* Neat modern dark male hair */}
          <path
            d="M72 62 C70 34, 88 26, 104 28 C122 30, 130 42, 128 62 C125 50, 118 44, 108 43 C96 42, 84 46, 72 62 Z"
            fill="#111827"
            stroke="#334155"
            strokeWidth={1.4}
          />
          <path d="M84 37 Q100 32 116 39" fill="none" stroke="#475569" strokeWidth={1.6} strokeLinecap="round" />

          {/* Calm eyebrows (no per-frame voice twitch) */}
          <line
            x1={86}
            y1={58 + browOffset}
            x2={95}
            y2={57 + browOffset}
            stroke="#1E293B"
            strokeWidth={2.4}
            strokeLinecap="round"
          />
          <line
            x1={105}
            y1={57 + browOffset}
            x2={114}
            y2={58 + browOffset}
            stroke="#1E293B"
            strokeWidth={2.4}
            strokeLinecap="round"
          />

          {/* Eyes (with natural blink) */}
          {isBlinking ? (
            <>
              <line x1={87} y1={67} x2={94} y2={67} stroke="#0F172A" strokeWidth={2.4} strokeLinecap="round" />
              <line x1={106} y1={67} x2={113} y2={67} stroke="#0F172A" strokeWidth={2.4} strokeLinecap="round" />
            </>
          ) : (
            <>
              <circle cx={90.5} cy={67} r={3} fill="#0F172A" />
              <circle cx={109.5} cy={67} r={3} fill="#0F172A" />
              <circle cx={91.5} cy={65.8} r={1} fill="#FFFFFF" />
              <circle cx={110.5} cy={65.8} r={1} fill="#FFFFFF" />
            </>
          )}

          {/* Nose & smoothly interpolated speaking mouth */}
          <path d="M100 71 L98 76 L101 77" fill="none" stroke="#C59373" strokeWidth={1.7} strokeLinecap="round" />
          <path d={mouthPath} fill="none" stroke="#7C2D12" strokeWidth={2.2} strokeLinecap="round" opacity={1 - mouthOpen * 0.85} />
          {mouthOpen > 0.04 ? (
            <ellipse
              cx={100}
              cy={85.2}
              rx={(4.2 + mouthOpen * 2.4).toFixed(2)}
              ry={(0.9 + mouthOpen * 2.3).toFixed(2)}
              fill="#7C2D12"
              opacity={Math.min(1, mouthOpen * 1.4)}
            />
          ) : null}
        </g>
      </g>
    </svg>
  );
};
