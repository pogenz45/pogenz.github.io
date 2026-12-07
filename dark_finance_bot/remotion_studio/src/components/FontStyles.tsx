import React from "react";
import { staticFile } from "remotion";

export const FontStyles: React.FC = () => {
  return (
    <style>
      {`
        @font-face {
          font-family: 'BeVietnamPro';
          src: url('${staticFile("fonts/BeVietnamPro-Regular.ttf")}') format('truetype');
          font-weight: 400;
          font-style: normal;
        }
        @font-face {
          font-family: 'BeVietnamPro';
          src: url('${staticFile("fonts/BeVietnamPro-Bold.ttf")}') format('truetype');
          font-weight: 700;
          font-style: normal;
        }
        @font-face {
          font-family: 'BeVietnamPro';
          src: url('${staticFile("fonts/BeVietnamPro-Black.ttf")}') format('truetype');
          font-weight: 900;
          font-style: normal;
        }
        * {
          -webkit-font-smoothing: antialiased;
          -moz-osx-font-smoothing: grayscale;
        }
        svg text {
          text-rendering: geometricPrecision;
        }
        svg path, svg line, svg rect, svg circle, svg ellipse, svg polygon {
          shape-rendering: geometricPrecision;
        }
      `}
    </style>
  );
};
