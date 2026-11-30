import React from "react";
import { Composition, Still } from "remotion";
import { EmulatorNewsVideo } from "./EmulatorNewsVideo";
import { EditorialCoverPoster } from "./scenes/EditorialCoverPoster";
import { CoverPosterProps, coverPosterSchema, EmulatorVideoProps, emulatorVideoSchema } from "./types";

const defaultProps: EmulatorVideoProps = {
  uid: "demo:v1.0",
  channelName: "EMULATOR NEWS",
  sourceName: "Peanuts Native",
  version: "v0.1.9-1",
  sourceUrl: "https://github.com/igawa6/peanuts-native/releases/tag/v0.1.9-1",
  sourceDisplay: "github.com/igawa6/peanuts-native/releases",
  fps: 30,
  totalDurationInFrames: 180,
  visualTheme: "classic",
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

const defaultCoverProps: CoverPosterProps = {
  appBadge: "Port · Decomp · Recomp",
  appIcon: "🎮",
  headlineLine1: "KHÔNG CẦN GIẢ LẬP",
  headlineLine2: "3 CÁCH CHƠI",
  headlineLine3: "GAME CŨ CỰC MƯỢT",
  headlineAccentLine: 2,
  ribbonText: "PORT · DECOMP · RECOMP",
  accentColor: "#8B5CF6",
  proofTags: [
    { tag: "PORT", title: "Mã nguồn gốc", color: "#38BDF8" },
    { tag: "DECOMP", title: "Fan viết lại", color: "#FACC15" },
    { tag: "RECOMP", title: "Tool tự dịch", color: "#EC4899" },
  ],
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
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
      <Still
        id="EditorialCoverPoster"
        component={EditorialCoverPoster}
        schema={coverPosterSchema}
        width={1080}
        height={1920}
        defaultProps={defaultCoverProps}
      />
    </>
  );
};
