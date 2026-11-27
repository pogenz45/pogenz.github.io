import React from "react";
import { AbsoluteFill, Series, useCurrentFrame } from "remotion";
import { SceneShell } from "./components/SceneShell";
import {
  CommentCtaScene,
  ComparisonScene,
  GameGridScene,
  HookReleaseScene,
  StepsGuideScene,
} from "./scenes/SceneCards";
import { SfxCue, SfxTrack } from "./sfx/SfxTrack";
import { EmulatorVideoProps, SceneData } from "./types";
import { useVietnameseFont, vietnameseFontFamily } from "./useVietnameseFont";

const SCENE_SOUND_LEAD_FRAMES = 3;

const renderSceneBody = (scene: SceneData, props: EmulatorVideoProps) => {
  switch (scene.cardStyle) {
    case "hook_release":
      return <HookReleaseScene scene={scene} ownerAvatarFile={props.ownerAvatarFile} />;
    case "comparison":
      return <ComparisonScene scene={scene} />;
    case "game_grid":
      return <GameGridScene scene={scene} />;
    case "steps_guide":
      return <StepsGuideScene scene={scene} releaseScreenshotFile={props.releaseScreenshotFile} />;
    case "comment_cta":
      return <CommentCtaScene scene={scene} />;
  }
};

export const EmulatorNewsVideo: React.FC<EmulatorVideoProps> = (props) => {
  useVietnameseFont();
  const frame = useCurrentFrame();

  // Build synchronized SFX cue timeline across all scenes
  let cursor = 0;
  const sfxCues: SfxCue[] = props.scenes.flatMap((scene, i) => {
    const start = cursor;
    cursor += scene.durationInFrames;
    const cues: SfxCue[] = [
      { frame: i === 0 ? 0 : Math.max(0, start - SCENE_SOUND_LEAD_FRAMES), sound: "mallet" },
      ...scene.reveals.map((r) => ({
        frame: start + Math.round(scene.speechFrames * r.ratio),
        sound: r.sound,
      })),
    ];
    return cues;
  });

  // Gentle ambient orb drift across the entire clip
  const driftX = Math.sin(frame / 45) * 40;
  const driftY = Math.cos(frame / 55) * 35;
  const progressPct = Math.min(100, (frame / Math.max(1, props.totalDurationInFrames)) * 100);

  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(ellipse at 12% 28%, rgba(220, 38, 38, 0.28) 0%, transparent 52%), radial-gradient(ellipse at 88% 72%, rgba(14, 165, 233, 0.24) 0%, transparent 52%), #070D19",
        color: "#F8FAFC",
        fontFamily: vietnameseFontFamily,
      }}
    >
      {/* Subtle animated ambient orb */}
      <div
        style={{
          position: "absolute",
          left: 140 + driftX,
          top: 460 + driftY,
          width: 480,
          height: 480,
          borderRadius: "50%",
          background: "radial-gradient(circle, rgba(239, 68, 68, 0.16) 0%, transparent 70%)",
          pointerEvents: "none",
        }}
      />

      {/* Crisp dark tech grid */}
      <AbsoluteFill
        style={{
          backgroundImage:
            "linear-gradient(rgba(148, 163, 184, 0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(148, 163, 184, 0.06) 1px, transparent 1px)",
          backgroundSize: "84px 84px",
        }}
      />

      {/* Top channel brand pill (y = 154px, safely below top nav) */}
      <div
        style={{
          position: "absolute",
          top: 154,
          left: 52,
          right: 110,
          display: "flex",
          justifyContent: "center",
        }}
      >
        <div
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 10,
            padding: "9px 24px",
            borderRadius: 999,
            background: "rgba(15, 23, 42, 0.78)",
            border: "1.5px solid rgba(56, 189, 248, 0.45)",
            fontSize: 22,
            fontWeight: 800,
            letterSpacing: 1.2,
            color: "#E2E8F0",
            textTransform: "uppercase",
          }}
        >
          <span style={{ color: "#F59E0B" }}>⚡</span>
          <span>{props.channelName}</span>
        </div>
      </div>

      {/* Synchronized procedural SFX track */}
      <SfxTrack cues={sfxCues} />

      {/* Main Series of Animated Scenes */}
      <Series>
        {props.scenes.map((scene, idx) => (
          <Series.Sequence key={`${scene.beatIndex}-${scene.cardStyle}`} durationInFrames={scene.durationInFrames}>
            <SceneShell
              scene={scene}
              sceneIndex={idx}
              totalScenes={props.scenes.length}
              sourceDisplay={props.sourceDisplay}
            >
              {renderSceneBody(scene, props)}
            </SceneShell>
          </Series.Sequence>
        ))}
      </Series>

      {/* Continuous global progress bar right above step badges (y = 1218) */}
      <div
        style={{
          position: "absolute",
          top: 1216,
          left: 52,
          right: 196,
          height: 6,
          borderRadius: 999,
          background: "rgba(255, 255, 255, 0.14)",
          overflow: "hidden",
        }}
      >
        <div
          style={{
            width: `${progressPct}%`,
            height: "100%",
            borderRadius: 999,
            background: "linear-gradient(90deg, #EF4444 0%, #38BDF8 100%)",
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
