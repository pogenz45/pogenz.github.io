import React from "react";
import { Composition } from "remotion";
import { EmulatorNewsVideo } from "./EmulatorNewsVideo";
import { EmulatorVideoProps, emulatorVideoSchema } from "./types";

const defaultProps: EmulatorVideoProps = {
  uid: "demo:v1.0",
  channelName: "EMULATOR NEWS",
  sourceName: "Peanuts Native",
  version: "v0.1.9-1",
  sourceUrl: "https://github.com/igawa6/peanuts-native/releases/tag/v0.1.9-1",
  sourceDisplay: "github.com/igawa6/peanuts-native/releases",
  fps: 30,
  totalDurationInFrames: 180,
  scenes: [
    {
      beatIndex: 1,
      label: "Hook",
      cardStyle: "hook_release",
      bannerTop: "PEANUTS NATIVE 0.1.9",
      bannerBottom: "Thêm 11 game Switch nặng chạy trên Android!",
      showBanner: true,
      cardTitle: "igawa6/peanuts-native · v0.1.9-1",
      cardSubtitle: "27/11/2026 · 87 Game Switch · APK 84.1 MB",
      calloutBadge: "87 GAME (+11 MỚI)",
      bullets: [
        "One Piece: Pirate Warriors 4 — 30/60 FPS (Turnip)",
        "FINAL FANTASY XII & FF Pixel Remaster (60 FPS)",
      ],
      highlightIndex: 0,
      redFlash: false,
      narration: "Peanuts Native 0.1.9 vừa ra mắt!",
      audioFile: "sfx/outro/chime.wav",
      speechFrames: 150,
      durationInFrames: 180,
      cues: [{ startFrame: 0, endFrame: 150, text: "Peanuts Native 0.1.9 vừa ra mắt!" }],
      reveals: [{ ratio: 0.25, sound: "pop" }],
    },
  ],
};

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="EmulatorNewsVideo"
      component={EmulatorNewsVideo}
      schema={emulatorVideoSchema}
      width={1080}
      height={1920}
      fps={30}
      durationInFrames={180}
      defaultProps={defaultProps}
      calculateMetadata={({ props }) => ({
        durationInFrames: Math.max(30, props.totalDurationInFrames),
        fps: props.fps || 30,
        width: 1080,
        height: 1920,
      })}
    />
  );
};
