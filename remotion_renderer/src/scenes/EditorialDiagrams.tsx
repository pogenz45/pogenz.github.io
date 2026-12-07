import React from "react";
import { Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { SceneData } from "../types";
import { monoFontFamily } from "../useVietnameseFont";

const CATEGORY_DEFAULT_COLORS = ["#38BDF8", "#FACC15", "#EC4899", "#34D399"];

const ActorSvgIcon: React.FC<{ kind: "pencil" | "gear" | "cpu" | "bolt"; color: string }> = ({ kind, color }) => {
  if (kind === "pencil") {
    return (
      <svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M12 20h9" />
        <path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z" />
      </svg>
    );
  }
  if (kind === "cpu") {
    return (
      <svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
        <rect x="4" y="4" width="16" height="16" rx="2" />
        <rect x="9" y="9" width="6" height="6" />
        <path d="M9 1v3M15 1v3M9 20v3M15 20v3M20 9h3M20 14h3M1 9h3M1 14h3" />
      </svg>
    );
  }
  if (kind === "bolt") {
    return (
      <svg width="46" height="46" viewBox="0 0 24 24" fill={color}>
        <path d="M13 2 3 14h8l-1 8 10-12h-8l1-8z" />
      </svg>
    );
  }
  return (
    <svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="3.5" />
      <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09a1.65 1.65 0 0 0-1-1.51 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09a1.65 1.65 0 0 0 1.51-1 1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33h.08a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82v.08a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z" />
    </svg>
  );
};

/**
 * Component 1: StackedCategoryCards (#42 Port vs Decomp vs Recomp)
 * Three full-width dark translucent rounded cards with distinct neon border accents.
 */
export const EditorialCategoriesScene: React.FC<{ scene: SceneData }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const items =
    scene.editorial?.categories && scene.editorial.categories.length > 0
      ? scene.editorial.categories
      : scene.bullets.slice(0, 3).map((b, i) => {
          const [left, right = ""] = b.split("|", 2).map((s) => s.trim());
          return {
            tag: left.toUpperCase(),
            title: right || left,
            subtitle: "",
            color: CATEGORY_DEFAULT_COLORS[i % CATEGORY_DEFAULT_COLORS.length],
            badge: `0${i + 1}`,
          };
        });

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 24, width: "100%" }}>
      {items.slice(0, 3).map((item, idx) => {
        const color = item.color || CATEGORY_DEFAULT_COLORS[idx % CATEGORY_DEFAULT_COLORS.length];
        const delay = idx * 6;
        const p = spring({ frame: Math.max(0, frame - delay), fps, config: { damping: 16, stiffness: 150 } });
        const pulse = 0.86 + 0.14 * Math.sin(frame / 6 + idx * 1.4);

        return (
          <div
            key={idx}
            style={{
              opacity: p,
              transform: `translateX(${(1 - p) * (idx % 2 === 0 ? -42 : 42)}px) scale(${0.94 + 0.06 * p})`,
              height: 214,
              borderRadius: 26,
              background: `linear-gradient(115deg, rgba(15, 23, 42, 0.94) 0%, ${color}24 100%)`,
              border: `3px solid ${color}`,
              boxShadow: `0 16px 38px rgba(0, 0, 0, 0.55), 0 0 26px ${color}${Math.round(pulse * 48)
                .toString(16)
                .padStart(2, "0")}`,
              padding: "20px 26px",
              display: "flex",
              alignItems: "center",
              gap: 24,
              boxSizing: "border-box",
            }}
          >
            {/* Left Game/Concept Emblem Box */}
            <div
              style={{
                width: 144,
                height: 164,
                borderRadius: 18,
                background: `linear-gradient(160deg, ${color}44 0%, rgba(10, 13, 20, 0.96) 100%)`,
                border: `2px solid ${color}99`,
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                justifyContent: "center",
                gap: 8,
                flexShrink: 0,
                padding: 10,
                textAlign: "center",
              }}
            >
              <div style={{ fontSize: 44, fontWeight: 900, color }}>{item.badge || `0${idx + 1}`}</div>
              <div style={{ fontSize: 17, fontWeight: 800, color: "#E2E8F0", lineHeight: 1.2 }}>{item.title}</div>
            </div>

            {/* Right Bold Color-Coded Keyword */}
            <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: 8, minWidth: 0 }}>
              <div
                style={{
                  fontSize: 64,
                  fontWeight: 900,
                  color,
                  lineHeight: 1.0,
                  letterSpacing: 1.2,
                  textShadow: `0 4px 20px ${color}44`,
                }}
              >
                {item.tag}
              </div>
              {item.subtitle ? (
                <div style={{ fontSize: 24, fontWeight: 700, color: "#F1F5F9", lineHeight: 1.26 }}>{item.subtitle}</div>
              ) : null}
            </div>
          </div>
        );
      })}
    </div>
  );
};

/**
 * Component 2: SymmetricalCodeFlowDiagram (#42 Decomp vs Recomp)
 * Keeps identical Input/Output boxes while swapping accent color + central glowing actor badge.
 */
export const EditorialCodeFlowScene: React.FC<{ scene: SceneData }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cf = scene.editorial?.codeFlow || {
    modeBadge: scene.calloutBadge || "DECOMP",
    modeColor: "#FACC15",
    metricBadge: "Match",
    metricStart: 0,
    metricEnd: 100,
    metricSuffix: "%",
    inputLabel: "Machine code (Hex)",
    inputCode: ["27BDFFE8  AFBF0014", "0C001420  8FBF0014"],
    actorIcon: "pencil" as const,
    actorLabel: "By fans",
    outputLabel: "Readable source code",
    outputCode: ["void update_player(ctx) {", "  ctx->r29 = ADD32(a0, 16);", "}"],
  };

  const color = cf.modeColor || "#FACC15";
  const inSpring = spring({ frame, fps, config: { damping: 18, stiffness: 160 } });
  const midSpring = spring({ frame: Math.max(0, frame - 10), fps, config: { damping: 16, stiffness: 150 } });
  const outSpring = spring({ frame: Math.max(0, frame - 20), fps, config: { damping: 18, stiffness: 150 } });
  const spinDeg = cf.actorIcon === "gear" ? interpolate(frame, [0, 180], [0, 220]) : 0;

  const hasCounter = typeof cf.metricStart === "number" && typeof cf.metricEnd === "number";
  const liveMetricVal = hasCounter
    ? Math.round(
        interpolate(frame, [10, Math.max(35, scene.speechFrames * 0.72)], [cf.metricStart!, cf.metricEnd!], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.out(Easing.cubic),
        })
      )
    : null;

  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 18, width: "100%" }}>
      {/* Top Badge Row: [MODE] + [Match 0% -> 100%] */}
      <div style={{ display: "flex", alignItems: "center", gap: 16, justifyContent: "center" }}>
        <div
          style={{
            padding: "8px 24px",
            borderRadius: 14,
            background: `${color}26`,
            border: `2.5px solid ${color}`,
            color,
            fontSize: 28,
            fontWeight: 900,
            letterSpacing: 1,
          }}
        >
          {cf.modeBadge}
        </div>
        {cf.metricBadge ? (
          <div
            style={{
              padding: "8px 22px",
              borderRadius: 14,
              background: "#F8FAFC",
              color: "#0F172A",
              fontSize: 26,
              fontWeight: 900,
              fontFamily: monoFontFamily,
            }}
          >
            {liveMetricVal !== null ? `${cf.metricBadge} ${liveMetricVal}${cf.metricSuffix || ""}` : cf.metricBadge}
          </div>
        ) : null}
      </div>

      {/* Input Card: Machine code */}
      <div
        style={{
          width: "100%",
          opacity: inSpring,
          transform: `translateY(${(1 - inSpring) * 20}px)`,
          borderRadius: 22,
          background: "rgba(15, 23, 42, 0.94)",
          border: "2px solid rgba(56, 189, 248, 0.45)",
          padding: "18px 24px",
          boxShadow: "0 14px 30px rgba(0, 0, 0, 0.45)",
        }}
      >
        <div style={{ fontSize: 20, fontWeight: 700, color: "#94A3B8", marginBottom: 8, textTransform: "uppercase", letterSpacing: 1 }}>
          {cf.inputLabel}
        </div>
        {cf.inputCode.slice(0, 3).map((line, i) => (
          <div
            key={i}
            style={{
              fontFamily: monoFontFamily,
              fontSize: 25,
              fontWeight: 700,
              color: "#38BDF8",
              lineHeight: 1.4,
              letterSpacing: 0.6,
            }}
          >
            {line}
          </div>
        ))}
      </div>

      {/* Vertical Dotted Connector + Glowing Circular Actor Badge */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          gap: 22,
          opacity: midSpring,
          transform: `scale(${0.82 + 0.18 * midSpring})`,
        }}
      >
        <div
          style={{
            width: 108,
            height: 108,
            borderRadius: "50%",
            background: `${color}22`,
            border: `4px solid ${color}`,
            boxShadow: `0 0 34px ${color}66`,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            transform: `rotate(${spinDeg}deg)`,
          }}
        >
          <ActorSvgIcon kind={cf.actorIcon} color={color} />
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
          <div style={{ fontSize: 20, fontWeight: 700, color: "#94A3B8", textTransform: "uppercase" }}>Bộ xử lý</div>
          <div style={{ fontSize: 34, fontWeight: 900, color }}>{cf.actorLabel}</div>
        </div>
      </div>

      {/* Output Card: Readable / Generated Code */}
      <div
        style={{
          width: "100%",
          opacity: outSpring,
          transform: `translateY(${(1 - outSpring) * 24}px)`,
          borderRadius: 22,
          background: "rgba(15, 23, 42, 0.96)",
          border: `2.5px solid ${color}`,
          padding: "18px 24px",
          boxShadow: `0 16px 36px rgba(0, 0, 0, 0.5), 0 0 24px ${color}25`,
        }}
      >
        <div style={{ fontSize: 20, fontWeight: 700, color, marginBottom: 8, textTransform: "uppercase", letterSpacing: 1 }}>
          {cf.outputLabel}
        </div>
        {cf.outputCode.slice(0, 4).map((line, i) => (
          <div
            key={i}
            style={{
              fontFamily: monoFontFamily,
              fontSize: 24,
              fontWeight: 700,
              color: "#F8FAFC",
              lineHeight: 1.42,
            }}
          >
            {line}
          </div>
        ))}
      </div>
    </div>
  );
};

/**
 * Component 3: SplitContrastVSCard (#49 Dark Souls 6 GB RAM vs PS2 32 MB RAM)
 */
export const EditorialSplitVsScene: React.FC<{ scene: SceneData }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const vs = scene.editorial?.splitVs || {
    topTitle: scene.bullets[0]?.split("->")[0]?.trim() || scene.cardTitle,
    topSubtitle: "Yêu cầu gốc",
    topMetric: scene.calloutBadge || "6 GB RAM",
    topAccent: "#38BDF8",
    bottomTitle: scene.bullets[0]?.split("->")[1]?.trim() || scene.cardSubtitle,
    bottomSubtitle: "Phần cứng mục tiêu",
    bottomMetric: "32 MB RAM",
    bottomAccent: "#FACC15",
    vsLabel: "VS",
    bottomNote: scene.bullets[1] || "",
  };

  const topP = spring({ frame, fps, config: { damping: 18, stiffness: 150 } });
  const vsP = spring({ frame: Math.max(0, frame - 8), fps, config: { damping: 13, stiffness: 200 } });
  const botP = spring({ frame: Math.max(0, frame - 14), fps, config: { damping: 18, stiffness: 150 } });
  const topColor = vs.topAccent || "#38BDF8";
  const botColor = vs.bottomAccent || "#FACC15";

  return (
    <div style={{ position: "relative", display: "flex", flexDirection: "column", gap: 28, width: "100%" }}>
      {/* Top Heavyweight Card */}
      <div
        style={{
          opacity: topP,
          transform: `translateY(${(1 - topP) * -28}px)`,
          height: 296,
          borderRadius: 28,
          background: `linear-gradient(135deg, rgba(17, 24, 39, 0.96) 0%, ${topColor}28 100%)`,
          border: `2.5px solid ${topColor}88`,
          padding: "26px 28px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          boxShadow: "0 18px 40px rgba(0,0,0,0.5)",
          boxSizing: "border-box",
        }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 16 }}>
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            <div
              style={{
                display: "inline-flex",
                alignSelf: "flex-start",
                padding: "6px 16px",
                borderRadius: 10,
                background: `${topColor}25`,
                border: `1.5px solid ${topColor}`,
                color: topColor,
                fontSize: 20,
                fontWeight: 800,
              }}
            >
              {vs.topSubtitle || "TIÊU CHUẨN GỐC"}
            </div>
            <div style={{ fontSize: 38, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.15 }}>{vs.topTitle}</div>
          </div>
        </div>
        <div style={{ display: "flex", justifyContent: "flex-end" }}>
          <div
            style={{
              background: "#FFFFFF",
              color: "#0A0D14",
              fontSize: 48,
              fontWeight: 900,
              padding: "10px 28px",
              borderRadius: 18,
              boxShadow: "0 10px 26px rgba(0,0,0,0.45)",
              letterSpacing: -0.5,
            }}
          >
            {vs.topMetric}
          </div>
        </div>
      </div>

      {/* Centered Circular VS Badge */}
      <div
        style={{
          position: "absolute",
          top: "50%",
          left: "50%",
          transform: `translate(-50%, -50%) scale(${vsP})`,
          width: 104,
          height: 104,
          borderRadius: "50%",
          background: "#0A0D14",
          border: "5px solid #FFFFFF",
          boxShadow: "0 12px 34px rgba(0,0,0,0.8)",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontSize: 38,
          fontWeight: 900,
          color: "#FFFFFF",
          zIndex: 10,
        }}
      >
        {vs.vsLabel || "VS"}
      </div>

      {/* Bottom Underdog Highlighted Card */}
      <div
        style={{
          opacity: botP,
          transform: `translateY(${(1 - botP) * 28}px)`,
          height: 296,
          borderRadius: 28,
          background: `linear-gradient(135deg, rgba(17, 24, 39, 0.96) 0%, ${botColor}2E 100%)`,
          border: `3.5px solid ${botColor}`,
          padding: "26px 28px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          boxShadow: `0 18px 40px rgba(0,0,0,0.55), 0 0 32px ${botColor}30`,
          boxSizing: "border-box",
        }}
      >
        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          <div
            style={{
              display: "inline-flex",
              alignSelf: "flex-start",
              padding: "6px 16px",
              borderRadius: 10,
              background: `${botColor}26`,
              border: `1.5px solid ${botColor}`,
              color: botColor,
              fontSize: 20,
              fontWeight: 800,
            }}
          >
            {vs.bottomSubtitle || "ĐỘT PHÁ MỚI"}
          </div>
          <div style={{ fontSize: 38, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.15 }}>{vs.bottomTitle}</div>
        </div>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", gap: 12 }}>
          <div style={{ fontSize: 21, fontWeight: 700, color: "#CBD5E1" }}>{vs.bottomNote || ""}</div>
          <div
            style={{
              background: botColor,
              color: "#0A0D14",
              fontSize: 48,
              fontWeight: 900,
              padding: "10px 28px",
              borderRadius: 18,
              boxShadow: `0 10px 28px ${botColor}55`,
              letterSpacing: -0.5,
              flexShrink: 0,
            }}
          >
            {vs.bottomMetric}
          </div>
        </div>
      </div>
    </div>
  );
};

/**
 * Component 4: FrameTimeChartCard / Filmstrip / RAM Bar (#12 & #29)
 */
export const EditorialFrameChartScene: React.FC<{ scene: SceneData }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const fc = scene.editorial?.frameChart || {
    chartTitle: "Frame time",
    targetLabel: "16 ms",
    beforeLabel: "Trước (khựng shader): 28–42 ms",
    afterLabel: "Sau cập nhật: phẳng 16.6 ms (60 FPS)",
    beforePoints: [26, 42, 22, 38, 19, 44, 29, 36, 24, 40],
    afterPoints: [17, 16.5, 16.8, 16.4, 16.6, 16.5, 16.7, 16.5, 16.6, 16.5],
    mode: "frame_time" as const,
  };

  const drawProgress = interpolate(frame, [6, Math.max(42, scene.speechFrames * 0.65)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });

  const beforePts = fc.beforePoints && fc.beforePoints.length >= 4 ? fc.beforePoints : [28, 41, 24, 39, 21, 43, 30, 37, 25, 38];
  const afterPts = fc.afterPoints && fc.afterPoints.length >= 4 ? fc.afterPoints : [17, 16.6, 16.7, 16.5, 16.6, 16.5, 16.6, 16.5, 16.6, 16.5];

  const chartW = 700;
  const chartH = 260;
  const maxVal = 48;
  const toPath = (arr: number[]) =>
    arr
      .map((v, i) => {
        const x = (i / Math.max(1, arr.length - 1)) * chartW;
        const y = chartH - (Math.min(maxVal, Math.max(0, v)) / maxVal) * chartH;
        return `${i === 0 ? "M" : "L"} ${x.toFixed(1)} ${y.toFixed(1)}`;
      })
      .join(" ");

  const targetY = chartH - (16.6 / maxVal) * chartH;
  const skipLevels = fc.skipLevels && fc.skipLevels.length ? fc.skipLevels : ["0", "1", "2", "3"];
  const activeSkip = fc.activeSkipIndex ?? 2;
  const ramPct = fc.ramFreedPct ?? 55;
  const ramAnim = spring({ frame: Math.max(0, frame - 12), fps, config: { damping: 18, stiffness: 120 } });

  return (
    <div
      style={{
        width: "100%",
        borderRadius: 28,
        background: "rgba(15, 23, 42, 0.94)",
        border: "2px solid rgba(148, 163, 184, 0.25)",
        padding: "28px 28px",
        boxShadow: "0 20px 48px rgba(0,0,0,0.55)",
        display: "flex",
        flexDirection: "column",
        gap: 24,
        boxSizing: "border-box",
      }}
    >
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 16 }}>
        <div style={{ fontSize: 30, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.2 }}>{fc.chartTitle}</div>
        <div
          style={{
            padding: "6px 18px",
            borderRadius: 12,
            background: "rgba(245, 158, 11, 0.2)",
            border: "2px solid #F59E0B",
            color: "#FACC15",
            fontSize: 24,
            fontWeight: 900,
            fontFamily: monoFontFamily,
            flexShrink: 0,
            whiteSpace: "nowrap",
          }}
        >
          {fc.targetLabel}
        </div>
      </div>

      {/* Live Animated SVG Frame-Time Chart */}
      <div style={{ position: "relative", width: "100%", height: chartH + 24 }}>
        <svg viewBox={`0 0 ${chartW} ${chartH}`} style={{ width: "100%", height: chartH, overflow: "visible" }}>
          {/* Horizontal grid lines */}
          {[0.25, 0.5, 0.75].map((r, i) => (
            <line
              key={i}
              x1={0}
              x2={chartW}
              y1={chartH * r}
              y2={chartH * r}
              stroke="rgba(148,163,184,0.14)"
              strokeWidth="1.5"
            />
          ))}
          {/* 16ms Target Dashed Line */}
          <line
            x1={0}
            x2={chartW}
            y1={targetY}
            y2={targetY}
            stroke="#FACC15"
            strokeWidth="2.5"
            strokeDasharray="10 8"
            opacity="0.85"
          />
          {/* Spiky Before Line (muted red) */}
          <path
            d={toPath(beforePts)}
            fill="none"
            stroke="#EF4444"
            strokeWidth="4.5"
            strokeLinecap="round"
            strokeLinejoin="round"
            opacity="0.52"
            strokeDasharray="1200"
            strokeDashoffset={1200 * (1 - Math.min(1, drawProgress * 1.4))}
          />
          {/* Smooth After Line (glowing orange/amber) */}
          <path
            d={toPath(afterPts)}
            fill="none"
            stroke="#F59E0B"
            strokeWidth="7"
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeDasharray="1200"
            strokeDashoffset={1200 * (1 - drawProgress)}
          />
        </svg>
      </div>

      {/* Legend Rows */}
      <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
        {fc.beforeLabel ? (
          <div style={{ display: "flex", alignItems: "center", gap: 12, fontSize: 22, fontWeight: 700, color: "#FCA5A5" }}>
            <span style={{ width: 22, height: 6, borderRadius: 4, background: "#EF4444", display: "inline-block" }} />
            <span>{fc.beforeLabel}</span>
          </div>
        ) : null}
        {fc.afterLabel ? (
          <div style={{ display: "flex", alignItems: "center", gap: 12, fontSize: 24, fontWeight: 800, color: "#FDE68A" }}>
            <span style={{ width: 22, height: 7, borderRadius: 4, background: "#F59E0B", display: "inline-block" }} />
            <span>{fc.afterLabel}</span>
          </div>
        ) : null}
      </div>

      {/* Optional Frame-Skip [0][1][2][3] Bar (#29) or RAM Freed Bar */}
      {fc.mode === "frame_skip" ? (
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 14, paddingTop: 6 }}>
          <div style={{ fontSize: 22, fontWeight: 800, color: "#CBD5E1" }}>Frame skip:</div>
          <div style={{ display: "flex", gap: 12 }}>
            {skipLevels.map((lv, idx) => {
              const isAct = idx === activeSkip;
              return (
                <div
                  key={idx}
                  style={{
                    width: 68,
                    height: 54,
                    borderRadius: 14,
                    background: isAct ? "#F59E0B" : "rgba(30, 41, 59, 0.9)",
                    border: isAct ? "2.5px solid #FDE68A" : "1.5px solid rgba(100,116,139,0.5)",
                    color: isAct ? "#0A0D14" : "#E2E8F0",
                    fontSize: 26,
                    fontWeight: 900,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                  }}
                >
                  {lv}
                </div>
              );
            })}
          </div>
        </div>
      ) : null}

      {fc.mode === "ram_bar" ? (
        <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
          <div style={{ display: "flex", justifyContent: "space-between", fontSize: 21, fontWeight: 800, color: "#CBD5E1" }}>
            <span>{fc.ramBeforeLabel || "RAM sử dụng"}</span>
            <span style={{ color: "#4ADE80" }}>{fc.ramAfterLabel || `Giải phóng -${ramPct}%`}</span>
          </div>
          <div style={{ width: "100%", height: 28, borderRadius: 12, background: "rgba(30,41,59,0.95)", overflow: "hidden", display: "flex" }}>
            <div
              style={{
                width: `${100 - ramPct * ramAnim}%`,
                height: "100%",
                background: "linear-gradient(90deg, #38BDF8, #2563EB)",
              }}
            />
            <div
              style={{
                width: `${ramPct * ramAnim}%`,
                height: "100%",
                background: "repeating-linear-gradient(45deg, rgba(74,222,128,0.28), rgba(74,222,128,0.28) 10px, rgba(34,197,94,0.12) 10px, rgba(34,197,94,0.12) 20px)",
                borderLeft: "3px dashed #4ADE80",
              }}
            />
          </div>
        </div>
      ) : null}
    </div>
  );
};

/**
 * Component 5: SettingsToggleCard + Strip HUD Telemetry (#12, #50, #3)
 */
export const EditorialSettingsUiScene: React.FC<{ scene: SceneData; releaseScreenshotFile?: string }> = ({
  scene,
  releaseScreenshotFile,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const ui = scene.editorial?.settingsUi || {
    panelTitle: scene.cardTitle || "Graphics → Advanced",
    rows: scene.bullets.slice(0, 3).map((b, i) => ({
      label: b.replace(/^[•\d.\s]+/, ""),
      description: i === scene.highlightIndex ? "Bật mục này để tối ưu tức thì" : "",
      enabled: i <= scene.highlightIndex,
      animateToggle: i === scene.highlightIndex,
    })),
    menuPath: scene.cardSubtitle || "",
    stripHud: ["DXVK 60.0 FPS", "1%L 56", "GPU 52%", "66°C", "Turnip T30"],
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 18, width: "100%" }}>
      {/* Optional Strip HUD Telemetry Preview (#50 / #3) */}
      {ui.stripHud && ui.stripHud.length > 0 ? (
        <div
          style={{
            borderRadius: 16,
            background: "rgba(2, 6, 23, 0.95)",
            border: "2px solid rgba(56, 189, 248, 0.55)",
            padding: "12px 18px",
            display: "flex",
            flexWrap: "wrap",
            alignItems: "center",
            justifyContent: "space-between",
            gap: 10,
            fontFamily: monoFontFamily,
          }}
        >
          {ui.stripHud.map((stat, si) => (
            <span
              key={si}
              style={{
                fontSize: 20,
                fontWeight: 900,
                color: si === 0 ? "#4ADE80" : si === 1 ? "#FACC15" : "#E2E8F0",
              }}
            >
              {stat}
            </span>
          ))}
        </div>
      ) : null}

      {/* Optional Real Screenshot / GitHub Proof Window */}
      {releaseScreenshotFile ? (
        <div
          style={{
            height: 150,
            borderRadius: 20,
            overflow: "hidden",
            border: "2px solid rgba(250, 204, 21, 0.55)",
            background: "#0D1117",
            position: "relative",
          }}
        >
          <Img src={staticFile(releaseScreenshotFile)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          <div
            style={{
              position: "absolute",
              bottom: 8,
              right: 10,
              background: "rgba(10, 13, 20, 0.9)",
              color: "#FACC15",
              fontSize: 15,
              fontWeight: 800,
              padding: "4px 10px",
              borderRadius: 8,
            }}
          >
            BẰNG CHỨNG CHÍNH THỨC
          </div>
        </div>
      ) : null}

      {/* Reconstructed Settings Toggle Panel (#12 Immediate GPU fences) */}
      <div
        style={{
          borderRadius: 26,
          background: "rgba(15, 23, 42, 0.95)",
          border: "2px solid rgba(148, 163, 184, 0.28)",
          padding: "22px 24px",
          display: "flex",
          flexDirection: "column",
          gap: 16,
          boxShadow: "0 18px 44px rgba(0,0,0,0.5)",
        }}
      >
        <div style={{ fontSize: 23, fontWeight: 800, color: "#94A3B8", textTransform: "uppercase", letterSpacing: 1 }}>
          {ui.panelTitle}
        </div>
        {ui.rows.slice(0, 4).map((row, idx) => {
          const flipFrame = 14 + idx * 8;
          const toggleProgress = row.animateToggle
            ? spring({ frame: Math.max(0, frame - flipFrame), fps, config: { damping: 15, stiffness: 180 } })
            : row.enabled
              ? 1
              : 0;
          const isOn = toggleProgress > 0.5;
          return (
            <div
              key={idx}
              style={{
                borderRadius: 18,
                background: row.animateToggle ? "rgba(30, 41, 59, 0.98)" : "rgba(17, 24, 39, 0.85)",
                border: row.animateToggle ? "2.5px solid #F59E0B" : "1.5px solid rgba(71,85,105,0.45)",
                padding: "16px 20px",
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                gap: 18,
                boxShadow: row.animateToggle ? "0 0 24px rgba(245, 158, 11, 0.24)" : "none",
              }}
            >
              <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: 4 }}>
                <div style={{ fontSize: 25, fontWeight: 800, color: "#FFFFFF", lineHeight: 1.2 }}>{row.label}</div>
                {row.description ? (
                  <div style={{ fontSize: 19, fontWeight: 600, color: "#94A3B8", lineHeight: 1.25 }}>{row.description}</div>
                ) : null}
              </div>
              {/* Animated Toggle Switch */}
              <div
                style={{
                  width: 78,
                  height: 44,
                  borderRadius: 999,
                  background: isOn ? "#F59E0B" : "#334155",
                  padding: 5,
                  display: "flex",
                  alignItems: "center",
                  flexShrink: 0,
                  boxSizing: "border-box",
                }}
              >
                <div
                  style={{
                    width: 34,
                    height: 34,
                    borderRadius: "50%",
                    background: "#FFFFFF",
                    transform: `translateX(${toggleProgress * 34}px)`,
                    boxShadow: "0 3px 10px rgba(0,0,0,0.45)",
                  }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

/**
 * Component 6: HonestCatchStamp (#49 "The catch" — tilted red rubber stamp)
 */
export const EditorialCatchStampScene: React.FC<{ scene: SceneData }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cs = scene.editorial?.catchStamp || {
    cardTitle: scene.cardTitle || "Giới hạn cần biết trước khi thử",
    cardSubtitle: scene.cardSubtitle || "Minh bạch thực tế — không giật tít",
    stampText: scene.calloutBadge || "CHƯA CHƠI ỔN ĐỊNH",
    caveats: scene.bullets.slice(0, 3),
  };

  const stampSpring = spring({ frame: Math.max(0, frame - 10), fps, config: { damping: 11, stiffness: 220 } });
  const stampScale = interpolate(stampSpring, [0, 1], [2.4, 1]);
  const stampOpacity = interpolate(frame, [9, 13], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <div
      style={{
        position: "relative",
        width: "100%",
        borderRadius: 28,
        background: "linear-gradient(180deg, rgba(24, 18, 28, 0.96) 0%, rgba(12, 15, 24, 0.98) 100%)",
        border: "2.5px solid rgba(239, 68, 68, 0.55)",
        padding: "30px 28px",
        boxShadow: "0 22px 50px rgba(0, 0, 0, 0.6)",
        display: "flex",
        flexDirection: "column",
        gap: 22,
        boxSizing: "border-box",
      }}
    >
      <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
        <div style={{ fontSize: 34, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.2 }}>{cs.cardTitle}</div>
        {cs.cardSubtitle ? (
          <div style={{ fontSize: 22, fontWeight: 600, color: "#94A3B8" }}>{cs.cardSubtitle}</div>
        ) : null}
      </div>

      {/* Slammed Tilted Red Rubber Stamp */}
      <div style={{ display: "flex", justifyContent: "center", padding: "14px 0" }}>
        <div
          style={{
            opacity: stampOpacity,
            transform: `rotate(-7deg) scale(${stampScale})`,
            border: "6px solid #EF4444",
            borderRadius: 16,
            padding: "14px 32px",
            background: "rgba(239, 68, 68, 0.14)",
            color: "#FCA5A5",
            fontSize: 40,
            fontWeight: 900,
            letterSpacing: 2,
            textTransform: "uppercase",
            textAlign: "center",
            boxShadow: "0 0 34px rgba(239, 68, 68, 0.35)",
          }}
        >
          {cs.stampText}
        </div>
      </div>

      {/* Honest Caveat Bullets */}
      <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
        {cs.caveats.slice(0, 3).map((item, idx) => (
          <div
            key={idx}
            style={{
              borderRadius: 16,
              background: "rgba(30, 41, 59, 0.78)",
              border: "1.5px solid rgba(239, 68, 68, 0.35)",
              padding: "14px 18px",
              display: "flex",
              alignItems: "center",
              gap: 14,
              fontSize: 23,
              fontWeight: 700,
              color: "#F1F5F9",
              lineHeight: 1.26,
            }}
          >
            <span style={{ color: "#EF4444", fontSize: 26, fontWeight: 900 }}>!</span>
            <span>{item.replace(/^[•\-!\s]+/, "")}</span>
          </div>
        ))}
      </div>
    </div>
  );
};

/**
 * Component 7: TikTok-Native Editorial Outro (#42 / #12 / #3 adapted to Rule [R-14] — NO YouTube SUBSCRIBE!)
 */
export const EditorialOutroScene: React.FC<{ scene: SceneData; accentColor: string }> = ({ scene, accentColor }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const outro = scene.editorial?.outro || {
    line1: scene.cardTitle || "Tóm gọn 1 câu",
    line2: scene.cardSubtitle || "bạn chọn bên nào?",
    ctaPill1: "LƯU LẠI 🔖",
    ctaPill2: "COMMENT CHIP 💬",
    closingPill: "Lưu lại test thử ngay 🔖",
    deviceFooter: "",
  };
  // Never render retention-killing goodbye phrases ("Hẹn gặp ở video tiếp theo...")
  const safeClosingPill =
    outro.closingPill && !outro.closingPill.toLowerCase().includes("hẹn gặp")
      ? outro.closingPill
      : "Comment chip máy bạn bên dưới 👇";

  const p1 = spring({ frame: Math.max(0, frame - 4), fps, config: { damping: 16, stiffness: 160 } });
  const p2 = spring({ frame: Math.max(0, frame - 12), fps, config: { damping: 16, stiffness: 160 } });
  const pulse = 1 + 0.025 * Math.sin(frame / 5);

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: 34,
        textAlign: "center",
        width: "100%",
      }}
    >
      <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
        <div style={{ fontSize: 54, fontWeight: 900, color: "#FFFFFF", lineHeight: 1.15 }}>{outro.line1}</div>
        <div style={{ fontSize: 48, fontWeight: 900, color: accentColor || "#FACC15", lineHeight: 1.15 }}>{outro.line2}</div>
      </div>

      {/* Dual TikTok-Native Action Pills (Rule [R-14]: Save + Comment, NEVER YouTube Subscribe) */}
      <div style={{ display: "flex", gap: 18, justifyContent: "center", flexWrap: "wrap" }}>
        <div
          style={{
            opacity: p1,
            transform: `scale(${p1 * pulse})`,
            padding: "20px 30px",
            borderRadius: 22,
            background: "linear-gradient(135deg, #2563EB, #1D4ED8)",
            border: "2.5px solid #93C5FD",
            color: "#FFFFFF",
            fontSize: 30,
            fontWeight: 900,
            boxShadow: "0 14px 32px rgba(37, 99, 235, 0.45)",
          }}
        >
          {outro.ctaPill1}
        </div>
        <div
          style={{
            opacity: p2,
            transform: `scale(${p2})`,
            padding: "20px 30px",
            borderRadius: 22,
            background: "rgba(30, 41, 59, 0.95)",
            border: `2.5px solid ${accentColor || "#A78BFA"}`,
            color: "#FFFFFF",
            fontSize: 30,
            fontWeight: 900,
            boxShadow: "0 14px 32px rgba(0, 0, 0, 0.45)",
          }}
        >
          {outro.ctaPill2}
        </div>
      </div>

      {/* High-Retention Prompt Pill (replaces retention-killing sign-off) */}
      <div
        style={{
          padding: "16px 34px",
          borderRadius: 999,
          background: "#FACC15",
          color: "#0A0D14",
          fontSize: 30,
          fontWeight: 900,
          boxShadow: "0 14px 34px rgba(250, 204, 21, 0.4)",
        }}
      >
        {safeClosingPill}
      </div>

      {outro.deviceFooter ? (
        <div style={{ fontSize: 22, fontWeight: 700, color: "#94A3B8", fontFamily: monoFontFamily }}>
          {outro.deviceFooter}
        </div>
      ) : null}
    </div>
  );
};
