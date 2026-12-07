import React from "react";
import { AbsoluteFill, Audio, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { SceneData } from "../types";

interface EditorialSceneShellProps {
  scene: SceneData;
  sceneIndex: number;
  totalScenes: number;
  topicPill: string;
  topicIcon?: string;
  accentColor: string;
  globalProgressPct: number;
  children: React.ReactNode;
}

const getContrastTextColor = (hexColor: string): string => {
  const clean = (hexColor || "").replace("#", "").trim();
  if (clean.length !== 6) return "#FFFFFF";
  const r = parseInt(clean.slice(0, 2), 16);
  const g = parseInt(clean.slice(2, 4), 16);
  const b = parseInt(clean.slice(4, 6), 16);
  if (Number.isNaN(r) || Number.isNaN(g) || Number.isNaN(b)) return "#FFFFFF";
  const luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255;
  return luminance > 0.62 ? "#090C12" : "#FFFFFF";
};

const pickActiveCueText = (scene: SceneData, frame: number): { text: string; age: number } => {
  if (scene.cues.length > 0) {
    const matched = scene.cues.find((c) => frame >= c.startFrame && frame <= c.endFrame);
    if (matched) return { text: matched.text, age: frame - matched.startFrame };
    if (frame < scene.cues[0].startFrame) return { text: scene.cues[0].text, age: 6 };
    const prev = [...scene.cues].reverse().find((c) => frame >= c.startFrame);
    if (prev) return { text: prev.text, age: frame - prev.startFrame };
  }
  return { text: scene.editorial?.bottomCaption || scene.narration, age: 10 };
};

/**
 * 4-Zone Vertical Editorial Shell (1080x1920) inspired directly by @muaz_emulation [R-11]:
 * - Zone 1 (y = 208..288, 10.8%..15.0%): Persistent rounded topic/version pill
 * - Zone 2 (y = 312..474, 16.2%..24.7%): Bold 1-4 word Scene Headline (+ optional accent metric)
 * - Zone 3 (y = 496..1246, 25.8%..64.9%): Center Visual Proof / Micro-Diagram Stage (left=56, right=196 -> 18.1%+ clearance)
 * - Zone 4 (y = 1272..1468, 66.2%..76.5%): Clean Dark Editorial Caption Box (23.5% bottom clearance above TikTok UI)
 */
export const EditorialSceneShell: React.FC<EditorialSceneShellProps> = ({
  scene,
  sceneIndex,
  totalScenes,
  topicPill,
  topicIcon,
  accentColor,
  globalProgressPct,
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const isFirst = sceneIndex === 0;
  const enter = isFirst ? 1 : spring({ frame, fps, config: { damping: 20, stiffness: 165 } });
  const exitOpacity = interpolate(frame, [scene.durationInFrames - 5, scene.durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const redFlashOpacity = scene.redFlash
    ? interpolate(frame, [0, 3, 9], [0, 0.28, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
    : 0;

  const ed = scene.editorial;
  const sceneAccent = ed?.accentColor || accentColor || "#8B5CF6";
  const headline = ed?.headline || scene.cardTitle;
  const accentMetric = ed?.accentMetric || "";
  const accentSublabel = ed?.accentSublabel || "";
  const isOutro = scene.cardStyle === "editorial_outro";

  // In Zone 4, show synchronized spoken narration cue or menu-path takeaway pill
  const activeCue = pickActiveCueText(scene, frame);
  const bottomPillNote = ed?.settingsUi?.menuPath || ed?.bottomCaption || "";
  const cuePop = spring({ frame: Math.max(0, activeCue.age), fps, config: { damping: 22, stiffness: 240 } });

  return (
    <AbsoluteFill style={{ opacity: exitOpacity }}>
      <Audio src={staticFile(scene.audioFile)} />

      {/* ZONE 1: Persistent Topic / Version Pill (y = 212px, auto-contrast ink for bright yellow/cyan pills) */}
      <div
        style={{
          position: "absolute",
          top: 212,
          left: 56,
          right: 196,
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
        }}
      >
        <div
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 12,
            padding: "12px 30px",
            borderRadius: 999,
            background: accentColor || "#8B5CF6",
            color: getContrastTextColor(accentColor || "#8B5CF6"),
            fontSize: 28,
            fontWeight: 900,
            letterSpacing: 0.3,
            boxShadow: `0 10px 30px ${(accentColor || "#8B5CF6")}55`,
          }}
        >
          {topicIcon ? <span style={{ fontSize: 28 }}>{topicIcon}</span> : null}
          <span>{topicPill}</span>
        </div>
      </div>

      {/* ZONE 2: Concise Scene Headline (y = 308..474px) */}
      {!isOutro ? (
        <div
          style={{
            position: "absolute",
            top: 306,
            left: 56,
            right: 196,
            height: 168,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            textAlign: "center",
            gap: 6,
            opacity: enter,
            transform: `translateY(${(1 - enter) * 18}px)`,
          }}
        >
          <div
            style={{
              fontSize: accentMetric ? 48 : 58,
              fontWeight: 900,
              color: "#FFFFFF",
              lineHeight: 1.12,
              letterSpacing: -0.8,
              textShadow: "0 4px 20px rgba(0,0,0,0.65)",
            }}
          >
            {headline}
          </div>
          {accentMetric ? (
            <div style={{ display: "flex", alignItems: "baseline", gap: 14 }}>
              <span
                style={{
                  fontSize: 66,
                  fontWeight: 900,
                  color: "#FACC15",
                  lineHeight: 1.0,
                  letterSpacing: -1.2,
                  textShadow: "0 6px 24px rgba(250, 204, 21, 0.38)",
                }}
              >
                {accentMetric}
              </span>
              {accentSublabel ? (
                <span style={{ fontSize: 30, fontWeight: 800, color: "#E2E8F0" }}>{accentSublabel}</span>
              ) : null}
            </div>
          ) : null}
        </div>
      ) : null}

      {/* ZONE 3: Center Visual Proof / Micro-Diagram Stage (y = 492..1242px, x = 56..884px) */}
      <div
        style={{
          position: "absolute",
          top: isOutro ? 330 : 492,
          left: 56,
          right: 196,
          height: isOutro ? 910 : 748,
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          opacity: enter,
          transform: `translateY(${(1 - enter) * 24}px)`,
        }}
      >
        {children}
      </div>

      {/* ZONE 4: Dark Rounded Editorial Caption Box (y = 1266..1472px -> 23.3% above bottom UI) */}
      <div
        style={{
          position: "absolute",
          top: 1266,
          left: 56,
          right: 196,
          display: "flex",
          flexDirection: "column",
          gap: 10,
        }}
      >
        <div
          style={{
            minHeight: 132,
            borderRadius: 22,
            background: "rgba(5, 8, 15, 0.84)",
            border: `1.5px solid ${sceneAccent}55`,
            boxShadow: "0 14px 36px rgba(0, 0, 0, 0.55)",
            padding: "16px 26px",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            gap: 6,
            textAlign: "center",
          }}
        >
          <div
            style={{
              fontSize: 36,
              fontWeight: 800,
              color: "#FFFFFF",
              lineHeight: 1.26,
              transform: `scale(${0.96 + 0.04 * cuePop})`,
              textShadow: "0 2px 8px rgba(0,0,0,0.9)",
            }}
          >
            {activeCue.text}
          </div>
          {bottomPillNote && bottomPillNote !== activeCue.text ? (
            <div
              style={{
                fontSize: 21,
                fontWeight: 700,
                color: "#FACC15",
                letterSpacing: 0.2,
                opacity: 0.96,
              }}
            >
              {bottomPillNote}
            </div>
          ) : null}
        </div>

        {/* Thin sleek editorial timeline bar + beat counter (y ≈ 1420..1458px) */}
        <div style={{ display: "flex", alignItems: "center", gap: 14, padding: "0 6px" }}>
          <div
            style={{
              flex: 1,
              height: 6,
              borderRadius: 999,
              background: "rgba(255, 255, 255, 0.14)",
              overflow: "hidden",
            }}
          >
            <div
              style={{
                width: `${globalProgressPct}%`,
                height: "100%",
                borderRadius: 999,
                background: `linear-gradient(90deg, ${sceneAccent} 0%, #FACC15 100%)`,
              }}
            />
          </div>
          <div style={{ fontSize: 19, fontWeight: 800, color: "#94A3B8", letterSpacing: 1.5 }}>
            {String(sceneIndex + 1).padStart(2, "0")}/{String(totalScenes).padStart(2, "0")}
          </div>
        </div>
      </div>

      {/* Subtle Pattern Interrupt Flash */}
      {redFlashOpacity > 0 ? (
        <AbsoluteFill style={{ background: `rgba(239, 68, 68, ${redFlashOpacity})`, pointerEvents: "none" }} />
      ) : null}
    </AbsoluteFill>
  );
};
