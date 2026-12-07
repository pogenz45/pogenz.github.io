import React from "react";
import { AbsoluteFill, Img, Series, staticFile, useCurrentFrame } from "remotion";
import { EditorialSceneShell } from "./components/EditorialSceneShell";
import { SceneShell } from "./components/SceneShell";
import { EditorialCoverPoster } from "./scenes/EditorialCoverPoster";
import {
  EditorialCatchStampScene,
  EditorialCategoriesScene,
  EditorialCodeFlowScene,
  EditorialFrameChartScene,
  EditorialOutroScene,
  EditorialSettingsUiScene,
  EditorialSplitVsScene,
} from "./scenes/EditorialDiagrams";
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

const renderSceneBody = (scene: SceneData, props: EmulatorVideoProps, accentColor: string) => {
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
    case "editorial_categories":
      return <EditorialCategoriesScene scene={scene} />;
    case "editorial_code_flow":
      return <EditorialCodeFlowScene scene={scene} />;
    case "editorial_split_vs":
      return <EditorialSplitVsScene scene={scene} />;
    case "editorial_frame_chart":
      return <EditorialFrameChartScene scene={scene} />;
    case "editorial_settings_ui":
      return <EditorialSettingsUiScene scene={scene} releaseScreenshotFile={props.releaseScreenshotFile} />;
    case "editorial_catch_stamp":
      return <EditorialCatchStampScene scene={scene} />;
    case "editorial_outro":
      return <EditorialOutroScene scene={scene} accentColor={accentColor} />;
  }
};

export const EmulatorNewsVideo: React.FC<EmulatorVideoProps> = (props) => {
  useVietnameseFont();
  const frame = useCurrentFrame();

  const coverIntroFrames = props.coverPoster ? Math.max(0, props.coverIntroFrames ?? 0) : 0;
  const coverOverlay =
    coverIntroFrames > 0 && props.coverPoster && frame < coverIntroFrames ? (
      <AbsoluteFill style={{ zIndex: 100 }}>
        <EditorialCoverPoster
          {...props.coverPoster}
          releaseScreenshotFile={props.coverPoster.releaseScreenshotFile || props.releaseScreenshotFile}
        />
      </AbsoluteFill>
    ) : null;

  // Build synchronized SFX cue timeline across all scenes (shifted by coverIntroFrames)
  let cursor = coverIntroFrames;
  const sfxCues: SfxCue[] = props.scenes.flatMap((scene, i) => {
    const start = cursor;
    cursor += scene.durationInFrames;
    const cues: SfxCue[] = [
      { frame: i === 0 ? coverIntroFrames : Math.max(coverIntroFrames, start - SCENE_SOUND_LEAD_FRAMES), sound: "mallet" },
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
  const contentDuration = Math.max(1, props.totalDurationInFrames - coverIntroFrames);
  const progressPct = Math.min(100, (Math.max(0, frame - coverIntroFrames) / contentDuration) * 100);

  const isEditorial =
    props.visualTheme === "editorial" ||
    props.scenes.some((s) => s.cardStyle.startsWith("editorial_"));
  const accentColor = props.accentColor || "#8B5CF6";
  const topicPill = props.topicPill || `${props.sourceName}${props.version && props.version !== "TOFU" ? ` ${props.version}` : ""}`;

  // New @muaz_emulation 4-Zone Editorial Micro-Diagram Canvas [R-11]
  if (isEditorial) {
    const sweepX = ((frame * 5.5) % 1600) - 300;
    return (
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse at 16% 14%, ${accentColor}38 0%, transparent 50%), radial-gradient(ellipse at 86% 76%, ${accentColor}26 0%, transparent 52%), #0A0D14`,
          color: "#F8FAFC",
          fontFamily: vietnameseFontFamily,
          overflow: "hidden",
        }}
      >
        {/* Optional subtle real-game / app screenshot backdrop so canvas feels alive */}
        {props.releaseScreenshotFile ? (
          <AbsoluteFill style={{ opacity: 0.14, pointerEvents: "none" }}>
            <Img
              src={staticFile(props.releaseScreenshotFile)}
              style={{ width: "100%", height: "100%", objectFit: "cover", filter: "blur(5px) saturate(1.2)" }}
            />
            <AbsoluteFill
              style={{
                background:
                  "linear-gradient(180deg, rgba(10,13,20,0.78) 0%, rgba(10,13,20,0.45) 48%, rgba(10,13,20,0.88) 100%)",
              }}
            />
          </AbsoluteFill>
        ) : null}

        {/* Subtle ambient glow orb */}
        <div
          style={{
            position: "absolute",
            left: 160 + driftX,
            top: 420 + driftY,
            width: 520,
            height: 520,
            borderRadius: "50%",
            background: `radial-gradient(circle, ${accentColor}28 0%, transparent 70%)`,
            pointerEvents: "none",
          }}
        />

        {/* Living diagonal kinetic shimmer sweep */}
        <div
          style={{
            position: "absolute",
            top: -200,
            left: sweepX,
            width: 240,
            height: 2400,
            transform: "rotate(18deg)",
            background: `linear-gradient(90deg, transparent 0%, ${accentColor}12 50%, transparent 100%)`,
            pointerEvents: "none",
          }}
        />

        {/* Ultra-faint dark tech grid */}
        <AbsoluteFill
          style={{
            backgroundImage:
              "linear-gradient(rgba(148, 163, 184, 0.04) 1px, transparent 1px), linear-gradient(90deg, rgba(148, 163, 184, 0.04) 1px, transparent 1px)",
            backgroundSize: "96px 96px",
          }}
        />

        <SfxTrack cues={sfxCues} />

        <Series>
          {coverIntroFrames > 0 ? (
            <Series.Sequence key="cover-intro" durationInFrames={coverIntroFrames}>
              <AbsoluteFill />
            </Series.Sequence>
          ) : null}
          {props.scenes.map((scene, idx) => (
            <Series.Sequence key={`${scene.beatIndex}-${scene.cardStyle}`} durationInFrames={scene.durationInFrames}>
              <EditorialSceneShell
                scene={scene}
                sceneIndex={idx}
                totalScenes={props.scenes.length}
                topicPill={topicPill}
                topicIcon={props.topicIcon}
                accentColor={accentColor}
                globalProgressPct={progressPct}
              >
                {renderSceneBody(scene, props, scene.editorial?.accentColor || accentColor)}
              </EditorialSceneShell>
            </Series.Sequence>
          ))}
        </Series>
        {coverOverlay}
      </AbsoluteFill>
    );
  }

  // Classic EmulatorNewsVideo Canvas (100% preserved)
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
        {coverIntroFrames > 0 ? (
          <Series.Sequence key="cover-intro-classic" durationInFrames={coverIntroFrames}>
            <AbsoluteFill />
          </Series.Sequence>
        ) : null}
        {props.scenes.map((scene, idx) => (
          <Series.Sequence key={`${scene.beatIndex}-${scene.cardStyle}`} durationInFrames={scene.durationInFrames}>
            <SceneShell
              scene={scene}
              sceneIndex={idx}
              totalScenes={props.scenes.length}
              sourceDisplay={props.sourceDisplay}
            >
              {renderSceneBody(scene, props, accentColor)}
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
      {coverOverlay}
    </AbsoluteFill>
  );
};
