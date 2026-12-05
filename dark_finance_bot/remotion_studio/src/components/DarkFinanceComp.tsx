import React from "react";
import {
  AbsoluteFill,
  Audio,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { ACCENT_PALETTES, FONT_FAMILY } from "../theme";
import { DarkFinanceProps, SceneItem } from "../types";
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
  const { fps } = useVideoConfig();
  const isLandscape = width > height;
  const horizonRatio = isLandscape ? 0.78 : 0.71;
  const horizonY = Math.round(height * horizonRatio);

  const slideIn = spring({
    frame,
    fps,
    config: { damping: 17, stiffness: 130, mass: 0.85 },
  });
  const fadeOut = interpolate(
    frame,
    [Math.max(1, scene.durationFrames - 8), scene.durationFrames],
    [1, 0.12],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const mascotXOffset = interpolate(slideIn, [0, 1], [-48, 0]);
  const visualScale = interpolate(slideIn, [0, 1], [0.94, 1]);

  return (
    <AbsoluteFill style={{ fontFamily: FONT_FAMILY, opacity: fadeOut }}>
      <StarryBackdrop
        accentColor={scene.accentColor}
        horizonRatio={horizonRatio}
        width={width}
        height={height}
      />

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
      />

      {/* Main animated SVG stage — strictly above horizon (y <= 71%) and left of right-18% TikTok icon rail */}
      <div
        style={{
          position: "absolute",
          top: isLandscape ? 210 : 570,
          left: isLandscape ? 430 : 218,
          right: isLandscape ? 88 : 196,
          height: horizonY - (isLandscape ? 220 : 582),
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          transform: `scale(${visualScale})`,
          opacity: slideIn,
          zIndex: 14,
        }}
      >
        <SceneVisuals
          visualType={scene.visualType}
          accentColor={scene.accentColor}
          calloutValue={scene.calloutValue}
          calloutSub={scene.calloutSub}
          width={isLandscape ? 1160 : 620}
          height={isLandscape ? 580 : 540}
        />
      </div>

      {/* Minh Mascot anchored cleanly onto the y=71% horizon floor */}
      <div
        style={{
          position: "absolute",
          left: isLandscape ? 115 : 24,
          top: horizonY - Math.round(312 * (isLandscape ? 1.24 : 1.02)),
          transform: `translateX(${mascotXOffset}px)`,
          opacity: slideIn,
          zIndex: 16,
        }}
      >
        <MinhMascot
          pose={scene.mascotPose}
          accentColor={scene.accentColor}
          scale={isLandscape ? 1.24 : 1.02}
        />
      </div>
    </AbsoluteFill>
  );
};

export const DarkFinanceComp: React.FC<DarkFinanceProps> = (props) => {
  const frame = useCurrentFrame();
  const { width, height, totalFrames, coverFlashFrames, scenes, audioFile } = props;
  const isLandscape = width > height;
  const horizonRatio = isLandscape ? 0.78 : 0.71;
  const progressPct = Math.min(100, Math.max(0, (frame / Math.max(1, totalFrames)) * 100));

  // Find current scene accent color for progress indicator
  const activeScene =
    scenes.find((s) => frame >= s.startFrame && frame < s.startFrame + s.durationFrames) ?? scenes[0];
  const pal = ACCENT_PALETTES[activeScene?.accentColor ?? props.accentColor];

  return (
    <AbsoluteFill style={{ backgroundColor: "#060911", fontFamily: FONT_FAMILY }}>
      <FontStyles />

      {audioFile ? <Audio src={staticFile(audioFile)} /> : null}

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

      {/* Subtle reading progress bar tucked right on the horizon floor (y=71.2%, clear of bottom 25% TikTok UI) */}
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
              width: `${progressPct}%`,
              height: "100%",
              background: pal.main,
              boxShadow: `0 0 12px ${pal.glow}`,
            }}
          />
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
