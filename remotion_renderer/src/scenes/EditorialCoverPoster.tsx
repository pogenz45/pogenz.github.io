import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { CoverPosterProps } from "../types";
import { monoFontFamily, useVietnameseFont, vietnameseFontFamily } from "../useVietnameseFont";

/**
 * 4-Layer Editorial Cover Poster Thumbnail (1080x1920) — Rule [R-12] (@muaz_emulation Phase 3 #1-#51):
 * Layer 1: Top-left App Icon + Name/Version
 * Layer 2: Giant 2-3 line condensed ALL-CAPS Power Headline (White + Yellow/Green accent)
 * Layer 3: Tilted high-contrast white sub-ribbon with bold black text
 * Layer 4: Angled accent band + tilted GitHub/card proof preview in lower third
 */
export const EditorialCoverPoster: React.FC<CoverPosterProps> = (props) => {
  useVietnameseFont();
  const accent = props.accentColor || "#F59E0B";
  const lines = [props.headlineLine1, props.headlineLine2, props.headlineLine3].filter(Boolean) as string[];
  const maxChars = Math.max(...lines.map((l) => l.length), 8);
  const headlineSize =
    maxChars > 24
      ? 58
      : maxChars > 20
        ? 66
        : maxChars > 16
          ? 74
          : maxChars > 13
            ? 86
            : maxChars > 10
              ? 100
              : lines.length >= 3
                ? 110
                : 124;
  const defaultTags = props.proofTags || [];

  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse at 20% 15%, ${accent}38 0%, transparent 55%), #090C12`,
        fontFamily: vietnameseFontFamily,
        color: "#FFFFFF",
        overflow: "hidden",
      }}
    >
      {/* Layer 1: Top-left Brand / Version Strip */}
      <div
        style={{
          position: "absolute",
          top: 90,
          left: 64,
          right: 64,
          display: "flex",
          alignItems: "center",
          gap: 18,
        }}
      >
        <div
          style={{
            width: 68,
            height: 68,
            borderRadius: 18,
            background: `${accent}28`,
            border: `3px solid ${accent}`,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: 38,
          }}
        >
          {props.appIcon || "⚡"}
        </div>
        <div style={{ fontSize: 44, fontWeight: 900, letterSpacing: 0.4, color: "#F8FAFC" }}>{props.appBadge}</div>
      </div>

      {/* Layer 2: Giant Condensed Power Headline */}
      <div
        style={{
          position: "absolute",
          top: 230,
          left: 48,
          right: 48,
          height: 410,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          textAlign: "center",
          gap: 16,
        }}
      >
        {lines.map((ln, idx) => {
          const isAccent = idx + 1 === props.headlineAccentLine;
          return (
            <div
              key={idx}
              style={{
                fontSize: headlineSize,
                fontWeight: 900,
                lineHeight: 1.06,
                letterSpacing: -1.4,
                textTransform: "uppercase",
                maxWidth: "100%",
                whiteSpace: "normal",
                wordBreak: "keep-all",
                color: isAccent ? "#FACC15" : "#FFFFFF",
                textShadow: isAccent
                  ? "0 10px 34px rgba(250, 204, 21, 0.4)"
                  : "0 10px 30px rgba(0, 0, 0, 0.85)",
              }}
            >
              {ln}
            </div>
          );
        })}
      </div>

      {/* Layer 3: Tilted High-Contrast Sub-Ribbon */}
      <div
        style={{
          position: "absolute",
          top: 710,
          left: 0,
          right: 0,
          display: "flex",
          justifyContent: "center",
          zIndex: 5,
        }}
      >
        <div
          style={{
            transform: "rotate(-2.5deg)",
            background: "#FFFFFF",
            color: "#090C12",
            padding: "20px 54px",
            borderRadius: 12,
            fontSize: 46,
            fontWeight: 900,
            letterSpacing: 0.8,
            textTransform: "uppercase",
            boxShadow: "0 18px 40px rgba(0, 0, 0, 0.65)",
          }}
        >
          {props.ribbonText}
        </div>
      </div>

      {/* Layer 4: Angled Accent Band + Tilted Proof Card / Category Stack */}
      <div
        style={{
          position: "absolute",
          top: 970,
          left: -80,
          right: -80,
          bottom: -100,
          background: `linear-gradient(155deg, ${accent} 0%, ${accent}BB 100%)`,
          transform: "rotate(-5deg)",
        }}
      />

      <div
        style={{
          position: "absolute",
          top: 960,
          left: 72,
          right: 72,
          bottom: 130,
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          gap: 20,
          zIndex: 6,
        }}
      >
        {defaultTags.length > 0 ? (
          defaultTags.slice(0, 3).map((item, idx) => {
            const c = item.color || ["#38BDF8", "#FACC15", "#EC4899"][idx % 3];
            return (
              <div
                key={idx}
                style={{
                  transform: `rotate(${idx === 1 ? 1.5 : -1.5}deg)`,
                  borderRadius: 24,
                  background: "rgba(9, 12, 18, 0.94)",
                  border: `4px solid ${c}`,
                  padding: "24px 32px",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "space-between",
                  boxShadow: "0 20px 44px rgba(0,0,0,0.65)",
                }}
              >
                <div style={{ fontSize: 34, fontWeight: 800, color: "#E2E8F0" }}>{item.title}</div>
                <div style={{ fontSize: 58, fontWeight: 900, color: c, letterSpacing: 1 }}>{item.tag}</div>
              </div>
            );
          })
        ) : (
          <div
            style={{
              transform: "rotate(-2.5deg)",
              borderRadius: 26,
              background: "#0D1117",
              border: "3px solid rgba(255,255,255,0.22)",
              overflow: "hidden",
              boxShadow: "0 24px 60px rgba(0,0,0,0.75)",
              display: "flex",
              flexDirection: "column",
            }}
          >
            {props.releaseScreenshotFile ? (
              <Img
                src={staticFile(props.releaseScreenshotFile)}
                style={{ width: "100%", height: 390, objectFit: "cover", objectPosition: "top" }}
              />
            ) : null}
            <div style={{ padding: "28px 32px", display: "flex", flexDirection: "column", gap: 14 }}>
              <div style={{ fontSize: 34, fontWeight: 900, color: "#FFFFFF" }}>
                {props.proofTitle || props.appBadge}
              </div>
              {(props.proofLines || []).slice(0, 3).map((pl, pi) => (
                <div
                  key={pi}
                  style={{
                    fontSize: 25,
                    fontWeight: 700,
                    color: pi === 0 ? "#FACC15" : "#CBD5E1",
                    fontFamily: monoFontFamily,
                  }}
                >
                  ▸ {pl}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};
