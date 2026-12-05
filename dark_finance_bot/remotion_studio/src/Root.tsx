import React from "react";
import { Composition, Still } from "remotion";
import { CoverPosterCard } from "./components/CoverPosterCard";
import { DarkFinanceComp } from "./components/DarkFinanceComp";
import { DarkFinanceProps } from "./types";

const DEFAULT_PROPS: DarkFinanceProps = {
  episodeId: "ep01_billionaire_1_dollar_salary",
  title: "Tại sao tỷ phú chỉ nhận lương 1 đô la?",
  aspectRatio: "9:16",
  width: 1080,
  height: 1920,
  fps: 30,
  totalFrames: 300,
  coverFlashFrames: 6,
  accentColor: "amber",
  sourceLabel: "Nguồn: Tổng hợp",
  brandLabel: "MINH DÒNG TIỀN",
  episodeBadge: "",
  audioFile: "",
  cover: {
    line1: "Lương một đô một năm",
    line2: "Tiêu hàng trăm triệu đô?",
    visualType: "salary_vs_wealth",
    highlightBadge: "LƯƠNG: $1 / NĂM",
    accentColor: "amber",
  },
  scenes: [
    {
      id: "s1_hook",
      headlineLine1: "LƯƠNG MỘT ĐÔ",
      headlineLine2: "NHƯNG TIÊU TRĂM TRIỆU",
      accentColor: "amber",
      visualType: "salary_vs_wealth",
      mascotPose: "think",
      mascotSide: "left",
      calloutValue: "$1 / NĂM",
      calloutSub: "Thuế thu nhập: 0%",
      startFrame: 6,
      durationFrames: 294,
    },
  ],
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="DarkFinanceVideo"
        component={DarkFinanceComp as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={DEFAULT_PROPS.totalFrames}
        fps={DEFAULT_PROPS.fps}
        width={DEFAULT_PROPS.width}
        height={DEFAULT_PROPS.height}
        defaultProps={DEFAULT_PROPS as unknown as Record<string, unknown>}
        calculateMetadata={({ props }) => {
          const p = props as unknown as DarkFinanceProps;
          return {
            durationInFrames: Math.max(30, Number(p.totalFrames) || 300),
            fps: Number(p.fps) || 30,
            width: Number(p.width) || 1080,
            height: Number(p.height) || 1920,
          };
        }}
      />
      <Still
        id="DarkFinanceCover"
        component={CoverPosterCard as unknown as React.FC<Record<string, unknown>>}
        width={DEFAULT_PROPS.width}
        height={DEFAULT_PROPS.height}
        defaultProps={DEFAULT_PROPS as unknown as Record<string, unknown>}
        calculateMetadata={({ props }) => {
          const p = props as unknown as DarkFinanceProps;
          return {
            width: Number(p.width) || 1080,
            height: Number(p.height) || 1920,
          };
        }}
      />
    </>
  );
};
