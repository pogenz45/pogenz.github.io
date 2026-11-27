import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SubtitleCue } from "../types";

interface SafeSubtitleBoxProps {
  cues: SubtitleCue[];
  fallbackText: string;
  speechFrames: number;
}

const speechWeight = (chunk: string) => chunk.length + 5 * (chunk.match(/\d/g)?.length ?? 0);

function fallbackChunks(text: string): string[] {
  const words = text.trim().split(/\s+/);
  const chunks: string[] = [];
  let cur: string[] = [];
  for (let i = 0; i < words.length; i++) {
    cur.push(words[i]);
    if (/^\d/.test(words[i + 1] ?? "")) continue;
    if (cur.length >= 6 || (cur.length >= 3 && /[,.?!:]$/.test(words[i]))) {
      chunks.push(cur.join(" "));
      cur = [];
    }
  }
  if (cur.length) chunks.push(cur.join(" "));
  return chunks.length ? chunks : [text];
}

/**
 * Rule [R-05]: Hard burnt-in Bold Yellow (#FFD700) with crisp Black outline
 * Strictly inside TikTok UI Safe Zone: y = 55% - 62.8% (1056px - 1206px),
 * left = 48px, right >= 196px (18.1%+ clearance for TikTok right icon column).
 */
export const SafeSubtitleBox: React.FC<SafeSubtitleBoxProps> = ({ cues, fallbackText, speechFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  let activeText = "";
  let cueAgeFrames = 10;

  if (cues.length > 0) {
    const matched = cues.find((c) => frame >= c.startFrame && frame <= c.endFrame);
    if (matched) {
      activeText = matched.text;
      cueAgeFrames = frame - matched.startFrame;
    } else if (frame < cues[0].startFrame) {
      activeText = cues[0].text;
      cueAgeFrames = 6;
    } else {
      const prev = [...cues].reverse().find((c) => frame >= c.startFrame);
      if (prev && frame <= prev.endFrame + 8) {
        activeText = prev.text;
        cueAgeFrames = frame - prev.startFrame;
      }
    }
  } else {
    const chunks = fallbackChunks(fallbackText);
    const total = chunks.reduce((acc, ch) => acc + speechWeight(ch), 0);
    const pos = (frame / Math.max(1, speechFrames)) * total;
    let acc = 0;
    for (const ch of chunks) {
      acc += speechWeight(ch);
      if (pos <= acc) {
        activeText = ch;
        break;
      }
    }
    if (!activeText) activeText = chunks[chunks.length - 1];
  }

  const pop = spring({
    frame: Math.max(0, cueAgeFrames),
    fps,
    config: { damping: 20, stiffness: 260 },
  });

  return (
    <div
      style={{
        position: "absolute",
        top: 1054,
        left: 48,
        right: 196,
        height: 148,
        borderRadius: 20,
        background: "rgba(6, 10, 18, 0.80)",
        border: "1.5px solid rgba(148, 163, 184, 0.22)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        padding: "12px 24px",
        boxSizing: "border-box",
      }}
    >
      {activeText ? (
        <div
          style={{
            color: "#FFD700",
            fontSize: 42,
            fontWeight: 900,
            lineHeight: 1.24,
            textAlign: "center",
            transform: `scale(${0.94 + 0.06 * pop})`,
            textShadow:
              "-3px -3px 0 #000, 3px -3px 0 #000, -3px 3px 0 #000, 3px 3px 0 #000, 0 4px 10px rgba(0,0,0,0.95)",
            wordBreak: "break-word",
          }}
        >
          {activeText}
        </div>
      ) : null}
    </div>
  );
};
