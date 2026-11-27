import React from "react";
import { Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Reveal } from "../components/SceneShell";
import { SceneData } from "../types";
import { monoFontFamily } from "../useVietnameseFont";

const cardFrameStyle: React.CSSProperties = {
  width: "100%",
  height: "100%",
  borderRadius: 24,
  background: "linear-gradient(180deg, rgba(17, 25, 42, 0.96) 0%, rgba(12, 18, 32, 0.98) 100%)",
  border: "2px solid rgba(71, 95, 134, 0.65)",
  boxShadow: "0 20px 50px rgba(0, 0, 0, 0.55)",
  overflow: "hidden",
  display: "flex",
  flexDirection: "column",
};

const CardHeader: React.FC<{
  title: string;
  subtitle: string;
  badge: string;
  badgeColor: string;
  badgeTextColor?: string;
  avatarFile?: string;
}> = ({ title, subtitle, badge, badgeColor, badgeTextColor = "#FFFFFF", avatarFile }) => (
  <div
    style={{
      background: "rgba(25, 36, 58, 0.98)",
      padding: "16px 24px 14px",
      borderBottom: "1px solid rgba(100, 116, 139, 0.25)",
      display: "flex",
      flexDirection: "column",
      gap: 8,
    }}
  >
    <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 12 }}>
      <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
        <div style={{ display: "flex", gap: 8 }}>
          <span style={{ width: 13, height: 13, borderRadius: "50%", background: "#EF4444", display: "inline-block" }} />
          <span style={{ width: 13, height: 13, borderRadius: "50%", background: "#F59E0B", display: "inline-block" }} />
          <span style={{ width: 13, height: 13, borderRadius: "50%", background: "#22C55E", display: "inline-block" }} />
        </div>
        {avatarFile ? (
          <Img
            src={staticFile(avatarFile)}
            style={{ width: 30, height: 30, borderRadius: "50%", border: "2px solid #38BDF8", marginLeft: 6 }}
          />
        ) : null}
      </div>
      {badge ? (
        <div
          style={{
            background: badgeColor,
            color: badgeTextColor,
            fontSize: 19,
            fontWeight: 900,
            padding: "5px 16px",
            borderRadius: 11,
            letterSpacing: 0.4,
            whiteSpace: "nowrap",
          }}
        >
          {badge}
        </div>
      ) : null}
    </div>
    <div
      style={{
        fontSize: 26,
        fontWeight: 900,
        color: "#F8FAFC",
        lineHeight: 1.2,
        whiteSpace: "nowrap",
        overflow: "hidden",
        textOverflow: "ellipsis",
      }}
    >
      {title}
    </div>
    {subtitle ? (
      <div
        style={{
          fontSize: 19,
          fontWeight: 500,
          color: "#94A3B8",
          fontFamily: monoFontFamily,
          whiteSpace: "nowrap",
          overflow: "hidden",
          textOverflow: "ellipsis",
        }}
      >
        {subtitle}
      </div>
    ) : null}
  </div>
);

const revealFrame = (scene: SceneData, index: number): number => {
  const cue = scene.reveals[index];
  if (!cue) return index * 14;
  return Math.round(scene.speechFrames * cue.ratio);
};

export const HookReleaseScene: React.FC<{ scene: SceneData; ownerAvatarFile?: string }> = ({
  scene,
  ownerAvatarFile,
}) => {
  const frame = useCurrentFrame();
  const pulse = 0.78 + 0.22 * Math.sin(frame / 4);
  const bulletCount = Math.min(4, scene.bullets.length);
  const spotlightIdx = Math.min(bulletCount - 1, Math.floor((frame / Math.max(1, scene.speechFrames)) * bulletCount));

  return (
    <div style={cardFrameStyle}>
      <CardHeader
        title={scene.cardTitle}
        subtitle={scene.cardSubtitle}
        badge={scene.calloutBadge}
        badgeColor="linear-gradient(135deg, #EF4444, #DC2626)"
        avatarFile={ownerAvatarFile}
      />
      <div style={{ flex: 1, padding: "14px 20px 12px", display: "flex", flexDirection: "column", gap: 10 }}>
        {/* All 4 items visible at Frame 0 so thumbnail is 100% rich; active spotlight tracks voice */}
        {scene.bullets.slice(0, 4).map((raw, idx) => {
          const line = raw.replace(/^•\s*/, "").trim();
          const isHi = idx === scene.highlightIndex || idx === spotlightIdx;
          const isPrimary = idx === scene.highlightIndex;
          return (
            <div
              key={idx}
              style={{
                background: isPrimary
                  ? "rgba(69, 18, 30, 0.94)"
                  : isHi
                    ? "rgba(24, 42, 66, 0.96)"
                    : "rgba(24, 34, 52, 0.88)",
                border: isPrimary
                  ? `3px solid rgba(255, 59, 59, ${pulse})`
                  : isHi
                    ? "2px solid rgba(56, 189, 248, 0.85)"
                    : "1.5px solid rgba(71, 85, 105, 0.5)",
                borderRadius: 14,
                padding: "11px 16px",
                display: "flex",
                alignItems: "center",
                gap: 13,
                boxShadow: isPrimary ? "0 0 22px rgba(239, 68, 68, 0.32)" : "none",
              }}
            >
              <span
                style={{
                  width: isPrimary ? 18 : 10,
                  height: isPrimary ? 18 : 10,
                  borderRadius: "50%",
                  border: isPrimary ? "4px solid #FF3B3B" : "none",
                  background: isPrimary ? "transparent" : isHi ? "#38BDF8" : "#64748B",
                  flexShrink: 0,
                }}
              />
              <span style={{ fontSize: 21, fontWeight: isPrimary ? 800 : 700, color: "#FFFFFF", lineHeight: 1.24 }}>
                {line}
              </span>
            </div>
          );
        })}

        {/* Animated live audio waveform bar (Cuongyd196 Scene1Hook inspired) */}
        <div
          style={{
            marginTop: "auto",
            display: "flex",
            alignItems: "center",
            gap: 6,
            height: 34,
            padding: "0 8px",
          }}
        >
          {Array.from({ length: 28 }, (_, i) => {
            const h = 8 + Math.abs(Math.sin(frame / 4 + i * 0.55) * Math.cos(i * 0.35)) * 24;
            return (
              <div
                key={i}
                style={{
                  flex: 1,
                  height: h,
                  borderRadius: 4,
                  background: i % 3 === 0 ? "#EF4444" : "#38BDF8",
                  opacity: 0.85,
                }}
              />
            );
          })}
        </div>
      </div>
    </div>
  );
};

export const ComparisonScene: React.FC<{ scene: SceneData }> = ({ scene }) => {
  const frame = useCurrentFrame();
  // Active row tracks speech progress (inspired by sideCues spotlighting)
  const count = Math.min(4, scene.bullets.length);
  const activeIdx = Math.min(count - 1, Math.floor((frame / Math.max(1, scene.speechFrames)) * count));

  return (
    <div style={cardFrameStyle}>
      <CardHeader
        title={scene.cardTitle}
        subtitle={scene.cardSubtitle}
        badge={scene.calloutBadge}
        badgeColor="linear-gradient(135deg, #10B981, #059669)"
      />
      <div style={{ flex: 1, padding: "18px 22px", display: "flex", flexDirection: "column", gap: 13 }}>
        {scene.bullets.slice(0, 4).map((raw, idx) => {
          const isArrow = raw.includes("->");
          const [leftPart, rightPart] = isArrow ? raw.split("->", 2).map((s) => s.trim()) : ["Cập nhật", raw.trim()];
          const isActive = idx === activeIdx;
          const isPast = idx < activeIdx;
          const opacity = isActive ? 1 : isPast ? 0.84 : 0.72;
          return (
            <Reveal key={idx} delay={revealFrame(scene, idx)}>
              <div
                style={{
                  opacity,
                  background: isActive ? "rgba(22, 46, 62, 0.96)" : "rgba(24, 34, 52, 0.9)",
                  border: isActive ? "3px solid #34D399" : "1.5px solid rgba(71, 85, 105, 0.5)",
                  borderRadius: 15,
                  padding: "13px 16px",
                  display: "flex",
                  alignItems: "center",
                  gap: 12,
                  boxShadow: isActive ? "0 0 22px rgba(52, 211, 153, 0.28)" : "none",
                }}
              >
                <div style={{ flex: 1, fontSize: 19, fontWeight: 600, color: "#FCA5A5", lineHeight: 1.25 }}>
                  {leftPart}
                </div>
                <div
                  style={{
                    fontSize: 24,
                    fontWeight: 900,
                    color: isActive ? "#34D399" : "#64748B",
                    flexShrink: 0,
                  }}
                >
                  →
                </div>
                <div style={{ flex: 1.25, fontSize: 21, fontWeight: 800, color: "#ECFDF5", lineHeight: 1.25 }}>
                  {rightPart}
                </div>
              </div>
            </Reveal>
          );
        })}
      </div>
    </div>
  );
};

export const GameGridScene: React.FC<{ scene: SceneData }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const pulse = 0.78 + 0.22 * Math.sin(frame / 4);

  return (
    <div style={cardFrameStyle}>
      <CardHeader
        title={scene.cardTitle}
        subtitle={scene.cardSubtitle}
        badge={scene.calloutBadge}
        badgeColor="linear-gradient(135deg, #10B981, #059669)"
      />
      <div
        style={{
          flex: 1,
          padding: "16px 20px",
          display: "grid",
          gridTemplateColumns: "1fr 1fr",
          gap: 12,
          alignContent: "stretch",
        }}
      >
        {scene.bullets.slice(0, 6).map((entry, idx) => {
          const [gName, gTag = "Verified"] = entry.split("|", 2).map((s) => s.trim());
          const isHi = idx === scene.highlightIndex;
          return (
            <Reveal key={idx} delay={revealFrame(scene, idx)} style={{ display: "flex" }}>
              <div
                style={{
                  flex: 1,
                  background: isHi ? "rgba(56, 22, 34, 0.94)" : "rgba(30, 41, 59, 0.92)",
                  border: isHi
                    ? `3px solid rgba(255, 65, 65, ${pulse})`
                    : "1.5px solid rgba(71, 85, 105, 0.6)",
                  borderRadius: 15,
                  padding: "12px 14px",
                  display: "flex",
                  flexDirection: "column",
                  justifyContent: "space-between",
                  gap: 8,
                }}
              >
                <div style={{ fontSize: 20, fontWeight: 800, color: "#FFFFFF", lineHeight: 1.22 }}>{gName}</div>
                <div
                  style={{
                    background: "rgba(16, 185, 129, 0.22)",
                    border: "1px solid rgba(52, 211, 153, 0.45)",
                    color: "#A7F3D0",
                    fontSize: 16,
                    fontWeight: 700,
                    padding: "4px 10px",
                    borderRadius: 8,
                    whiteSpace: "nowrap",
                    overflow: "hidden",
                    textOverflow: "ellipsis",
                  }}
                >
                  {gTag}
                </div>
              </div>
            </Reveal>
          );
        })}
      </div>
    </div>
  );
};

export const StepsGuideScene: React.FC<{ scene: SceneData; releaseScreenshotFile?: string }> = ({
  scene,
  releaseScreenshotFile,
}) => {
  const frame = useCurrentFrame();
  const isThumb = Boolean(releaseScreenshotFile && releaseScreenshotFile.toLowerCase().endsWith(".jpg"));
  const scrollOffset = interpolate(frame, [8, Math.max(40, scene.speechFrames - 8)], [130, 450], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });
  const thumbScale = interpolate(frame, [0, Math.max(30, scene.speechFrames)], [1.0, 1.09], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <div style={cardFrameStyle}>
      <CardHeader
        title={scene.cardTitle}
        subtitle={scene.cardSubtitle}
        badge={scene.calloutBadge}
        badgeColor="linear-gradient(135deg, #EF4444, #DC2626)"
      />
      <div style={{ flex: 1, padding: "12px 18px", display: "flex", flexDirection: "column", gap: 9 }}>
        {releaseScreenshotFile ? (
          <Reveal delay={2}>
            <div
              style={{
                position: "relative",
                width: "100%",
                height: 126,
                borderRadius: 13,
                overflow: "hidden",
                border: "2px solid rgba(56, 189, 248, 0.55)",
                background: "#0D1117",
              }}
            >
              <Img
                src={staticFile(releaseScreenshotFile)}
                style={
                  isThumb
                    ? {
                        width: "100%",
                        height: "100%",
                        objectFit: "cover",
                        objectPosition: "center",
                        transform: `scale(${thumbScale})`,
                      }
                    : {
                        position: "absolute",
                        top: -scrollOffset,
                        left: 0,
                        width: "100%",
                        height: "auto",
                        maxWidth: "none",
                      }
                }
              />
              <div
                style={{
                  position: "absolute",
                  bottom: 6,
                  right: 8,
                  background: "rgba(15, 23, 42, 0.9)",
                  color: "#38BDF8",
                  fontSize: 13,
                  fontWeight: 800,
                  padding: "3px 9px",
                  borderRadius: 7,
                }}
              >
                {isThumb ? "NGUỒN PHÂN TÍCH YOUTUBE" : "ẢNH CHỤP TRANG CHÍNH THỨC"}
              </div>
            </div>
          </Reveal>
        ) : null}

        {scene.bullets.slice(0, 3).map((raw, idx) => {
          const line = raw.replace(/^\d+\.\s*/, "").trim();
          const isHi = idx === scene.highlightIndex;
          return (
            <Reveal key={idx} delay={revealFrame(scene, idx)}>
              <div
                style={{
                  background: isHi ? "rgba(69, 20, 30, 0.94)" : "rgba(26, 36, 56, 0.92)",
                  border: isHi ? "3px solid #FF3B3B" : "1.5px solid rgba(71, 85, 105, 0.55)",
                  borderRadius: 13,
                  padding: releaseScreenshotFile ? "9px 14px" : "18px 18px",
                  display: "flex",
                  alignItems: "center",
                  gap: 12,
                }}
              >
                <div
                  style={{
                    width: 34,
                    height: 34,
                    borderRadius: "50%",
                    background: isHi ? "#EF4444" : "#2563EB",
                    color: "#FFFFFF",
                    fontSize: 18,
                    fontWeight: 900,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    flexShrink: 0,
                  }}
                >
                  {idx + 1}
                </div>
                <div style={{ fontSize: releaseScreenshotFile ? 18 : 22, fontWeight: 700, color: "#FFFFFF", lineHeight: 1.22 }}>
                  {line}
                </div>
              </div>
            </Reveal>
          );
        })}
      </div>
    </div>
  );
};

export const CommentCtaScene: React.FC<{ scene: SceneData }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const ctaPulse = 1 + 0.018 * Math.sin(frame / 5);

  return (
    <div style={cardFrameStyle}>
      <CardHeader
        title={scene.cardTitle}
        subtitle={scene.cardSubtitle}
        badge={scene.calloutBadge}
        badgeColor="linear-gradient(135deg, #F59E0B, #D97706)"
        badgeTextColor="#0B1120"
      />
      <div style={{ flex: 1, padding: "24px 24px", display: "flex", flexDirection: "column", gap: 22, justifyContent: "center" }}>
        {/* Animated Comment Bubble Mockup [R-06] */}
        <Reveal delay={2}>
          <div
            style={{
              background: "#F8FAFC",
              borderRadius: 22,
              padding: "20px 22px",
              display: "flex",
              alignItems: "center",
              gap: 18,
              boxShadow: "0 14px 30px rgba(0, 0, 0, 0.35)",
            }}
          >
            <div
              style={{
                width: 64,
                height: 64,
                borderRadius: "50%",
                background: "linear-gradient(135deg, #EF4444, #DC2626)",
                color: "#FFFFFF",
                fontSize: 32,
                fontWeight: 900,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                flexShrink: 0,
              }}
            >
              ?
            </div>
            <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: 6 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 8, fontSize: 19, color: "#64748B", fontWeight: 600 }}>
                <span>@ban_choi_game · đang nhập</span>
                <span style={{ display: "inline-flex", gap: 4 }}>
                  {[0, 1, 2].map((d) => (
                    <span
                      key={d}
                      style={{
                        width: 7,
                        height: 7,
                        borderRadius: "50%",
                        background: "#EF4444",
                        display: "inline-block",
                        transform: `translateY(${Math.sin(frame / 3 + d * 1.4) * -4}px)`,
                      }}
                    />
                  ))}
                </span>
              </div>
              <div style={{ fontSize: 25, fontWeight: 900, color: "#0F172A", lineHeight: 1.25 }}>
                {scene.bullets[0] || "Snapdragon hay Dimensity?"}
              </div>
            </div>
          </div>
        </Reveal>

        {/* Big Pulsing Keyword CTA Box */}
        <Reveal delay={revealFrame(scene, 1)}>
          <div
            style={{
              transform: `scale(${ctaPulse})`,
              background: "linear-gradient(135deg, #EA580C 0%, #DC2626 100%)",
              borderRadius: 22,
              padding: "26px 26px",
              display: "flex",
              flexDirection: "column",
              gap: 12,
              boxShadow: "0 16px 36px rgba(234, 88, 12, 0.45)",
            }}
          >
            {scene.bullets.slice(1, 3).map((ln, li) => (
              <div key={li} style={{ fontSize: 26, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.28 }}>
                {ln}
              </div>
            ))}
          </div>
        </Reveal>
      </div>
    </div>
  );
};
