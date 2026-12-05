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
      `}
    </style>
  );
};
