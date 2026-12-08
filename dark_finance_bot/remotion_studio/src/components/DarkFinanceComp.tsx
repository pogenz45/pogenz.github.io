import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { Ep01CustomScenes } from "../episodes/ep01/Ep01CustomScenes";
import { Ep02CustomScenes } from "../episodes/ep02/Ep02CustomScenes";
import { Ep03CustomScenes } from "../episodes/ep03/Ep03CustomScenes";
import { ACCENT_PALETTES, FONT_FAMILY } from "../theme";
import { DarkFinanceProps, SceneItem } from "../types";
import { CameraStage } from "./CameraStage";
import { CoverPosterCard } from "./CoverPosterCard";
import { FontStyles } from "./FontStyles";
import { KineticHeadline } from "./KineticHeadline";
import { MinhMascot } from "./MinhMascot";
import { SceneVisuals } from "./SceneVisuals";
import { StarryBackdrop } from "./StarryBackdrop";
import { TopHeader } from "./TopHeader";

const SceneSlide: React.FC<{
  scene: SceneItem;
  width: number;
  height: number;
  sourceLabel: string;
  brandLabel: string;
  episodeBadge: string;
}> = ({ scene, width, height, sourceLabel, brandLabel, episodeBadge }) => {
  const frame = useCurrentFrame();
  const isLandscape = width > height;
  const horizonRatio = isLandscape ? 0.78 : 0.71;
  const horizonY = Math.round(height * horizonRatio);

  const layoutMode = scene.layoutMode ?? "classic";
  const cameraMotion = scene.cameraMotion ?? "slow_zoom_in";
  const transitionIn = scene.transitionIn ?? "pan_left";
  const subBeats = scene.subBeats ?? [];
  const voiceEnvelope = scene.voiceEnvelope ?? [];
  const voiceLevel =
    voiceEnvelope.length > 0
      ? voiceEnvelope[Math.min(voiceEnvelope.length - 1, Math.max(0, frame))] ?? 0
      : 0;

  const impactBeat = subBeats.find((s) =>
    ["crash_chart", "slice_tax", "margin_stamp", "crack_wage"].includes(s.action)
  );
  const shakeFrame = impactBeat ? impactBeat.triggerFrame : null;

  // Zero-overshoot smooth entry for classic mode
  const slideIn = interpolate(frame, [0, 16], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });
  const mascotXOffset = interpolate(slideIn, [0, 1], [-40, 0]);
  const visualScale = interpolate(slideIn, [0, 1], [0.96, 1]);

  const customKey = scene.customSceneKey ?? "";
  const isEp01Custom = customKey.startsWith("ep01_");
  const isEp02Custom = customKey.startsWith("ep02_");
  const isEp03Custom = customKey.startsWith("ep03_");
  const hasCustomScene = isEp01Custom || isEp02Custom || isEp03Custom;

  return (
    <AbsoluteFill style={{ fontFamily: FONT_FAMILY }}>
      {/* Rock-solid TopHeader & KineticHeadline OUTSIDE CameraStage -> ZERO subpixel text jitter! */}
      <TopHeader
        sourceLabel={sourceLabel}
        brandLabel={brandLabel}
        episodeBadge={episodeBadge}
        accentColor={scene.accentColor}
        isLandscape={isLandscape}
      />

      <KineticHeadline
        line1={scene.headlineLine1}
        line2={scene.headlineLine2}
        accentColor={scene.accentColor}
        isLandscape={isLandscape}
        durationFrames={scene.durationFrames}
        layoutMode={layoutMode}
        subBeats={subBeats}
      />

      {/* CameraStage wraps ONLY the animated graphic storytelling stage */}
      <CameraStage
        durationFrames={scene.durationFrames}
        cameraMotion={cameraMotion}
        transitionIn={transitionIn}
        accentColor={scene.accentColor}
        shakeFrame={shakeFrame}
      >
        {hasCustomScene ? (
          <div
            style={{
              position: "absolute",
              top: isLandscape ? 235 : 510,
              left: isLandscape ? 72 : 48,
              right: isLandscape ? 72 : 194,
              height: horizonY - (isLandscape ? 245 : 518),
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              zIndex: 15,
            }}
          >
            {isEp01Custom ? (
              <Ep01CustomScenes
                sceneKey={customKey}
                accentColor={scene.accentColor}
                subBeats={subBeats}
                voiceLevel={voiceLevel}
                width={isLandscape ? 1760 : 838}
                height={isLandscape ? 590 : 842}
              />
            ) : isEp02Custom ? (
              <Ep02CustomScenes
                sceneKey={customKey}
                accentColor={scene.accentColor}
                subBeats={subBeats}
                voiceLevel={voiceLevel}
                width={isLandscape ? 1760 : 838}
                height={isLandscape ? 590 : 842}
              />
            ) : (
              <Ep03CustomScenes
                sceneKey={customKey}
                accentColor={scene.accentColor}
                subBeats={subBeats}
                voiceLevel={voiceLevel}
                width={isLandscape ? 1760 : 838}
                height={isLandscape ? 590 : 842}
              />
            )}
          </div>
        ) : (
          <>
            <div
              style={{
                position: "absolute",
                top: isLandscape ? 210 : 570,
                left:
                  layoutMode === "full_scene" || layoutMode === "macro_zoom" || layoutMode === "data_cinema"
                    ? isLandscape
                      ? 120
                      : 60
                    : isLandscape
                      ? 430
                      : 218,
                right: isLandscape ? 88 : 196,
                height: horizonY - (isLandscape ? 220 : 582),
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                transform: slideIn >= 1 ? "none" : `scale(${visualScale.toFixed(4)})`,
                opacity: slideIn,
                zIndex: 14,
              }}
            >
              <SceneVisuals
                visualType={scene.visualType}
                accentColor={scene.accentColor}
                calloutValue={scene.calloutValue}
                calloutSub={scene.calloutSub}
                width={
                  layoutMode === "full_scene" || layoutMode === "macro_zoom" || layoutMode === "data_cinema"
                    ? isLandscape
                      ? 1480
                      : 790
                    : isLandscape
                      ? 1160
                      : 620
                }
                height={isLandscape ? 580 : 540}
              />
            </div>

            {layoutMode === "classic" || layoutMode === "mascot_in_world" ? (
              <div
                style={{
                  position: "absolute",
                  left: isLandscape ? 115 : 24,
                  top: horizonY - Math.round(312 * (isLandscape ? 1.24 : 1.02)),
                  transform: slideIn >= 1 ? "none" : `translate3d(${mascotXOffset.toFixed(2)}px, 0, 0)`,
                  opacity: slideIn,
                  zIndex: 16,
                }}
              >
                <MinhMascot
                  pose={scene.mascotPose}
                  accentColor={scene.accentColor}
                  scale={isLandscape ? 1.24 : 1.02}
                  voiceLevel={voiceLevel}
                />
              </div>
            ) : null}
          </>
        )}
      </CameraStage>
    </AbsoluteFill>
  );
};

export const DarkFinanceComp: React.FC<DarkFinanceProps> = (props) => {
  const frame = useCurrentFrame();
  const { width, height, totalFrames, coverFlashFrames, scenes, audioFile } = props;
  const isLandscape = width > height;
  const horizonRatio = isLandscape ? 0.78 : 0.71;
  const progressRatio = Math.min(1, Math.max(0, frame / Math.max(1, totalFrames)));

  const activeScene =
    scenes.find((s) => frame >= s.startFrame && frame < s.startFrame + s.durationFrames) ?? scenes[0];
  const activeAccent = activeScene?.accentColor ?? props.accentColor;
  const pal = ACCENT_PALETTES[activeAccent];

  return (
    <AbsoluteFill style={{ backgroundColor: "#060911", fontFamily: FONT_FAMILY }}>
      <FontStyles />

      {audioFile ? <Audio src={staticFile(audioFile)} /> : null}

      {/* Single continuous StarryBackdrop across all scenes -> stars & horizon NEVER jump or reset! */}
      {frame >= coverFlashFrames ? (
        <StarryBackdrop
          accentColor={activeAccent}
          horizonRatio={horizonRatio}
          width={width}
          height={height}
        />
      ) : null}

      {/* Embedded 0.20s (6 frames) Cover Poster Flash for crisp native TikTok/Shorts grid thumbnail */}
      {coverFlashFrames > 0 ? (
        <Sequence from={0} durationInFrames={coverFlashFrames}>
          <CoverPosterCard {...props} />
        </Sequence>
      ) : null}

      {/* Narrative Beat Scenes */}
      {scenes.map((scene) => (
        <Sequence key={scene.id} from={scene.startFrame} durationInFrames={scene.durationFrames}>
          <SceneSlide
            scene={scene}
            width={width}
            height={height}
            sourceLabel={props.sourceLabel}
            brandLabel={props.brandLabel}
            episodeBadge={props.episodeBadge}
          />
        </Sequence>
      ))}

      {/* GPU scaleX reading progress bar tucked cleanly on horizon floor (zero width reflow jitter!) */}
      {frame >= coverFlashFrames ? (
        <div
          style={{
            position: "absolute",
            top: Math.round(height * horizonRatio) - 1,
            left: Math.round(width * 0.06),
            width: Math.round(width * 0.88),
            height: 3,
            background: "rgba(148, 163, 184, 0.14)",
            borderRadius: 4,
            overflow: "hidden",
            zIndex: 30,
          }}
        >
          <div
            style={{
              width: "100%",
              height: "100%",
              transformOrigin: "left center",
              transform: `scaleX(${progressRatio.toFixed(4)})`,
              background: pal.main,
              boxShadow: `0 0 12px ${pal.glow}`,
            }}
          />
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
