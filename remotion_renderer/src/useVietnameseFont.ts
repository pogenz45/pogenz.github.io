import { useEffect, useState } from "react";
import { cancelRender, continueRender, delayRender, staticFile } from "remotion";

export const vietnameseFontFamily = '"Be Vietnam Pro", "Segoe UI", Arial, sans-serif';
export const monoFontFamily = 'Consolas, "Courier New", monospace';

let fontPromise: Promise<void> | undefined;

function loadFonts(): Promise<void> {
  if (!fontPromise) {
    fontPromise = Promise.all([
      new FontFace("Be Vietnam Pro", `url("${staticFile("fonts/BeVietnamPro-Regular.ttf")}")`, {
        weight: "400 600",
      }).load(),
      new FontFace("Be Vietnam Pro", `url("${staticFile("fonts/BeVietnamPro-Bold.ttf")}")`, {
        weight: "700 800",
      }).load(),
      new FontFace("Be Vietnam Pro", `url("${staticFile("fonts/BeVietnamPro-Black.ttf")}")`, {
        weight: "900",
      }).load(),
    ]).then((fonts) => {
      fonts.forEach((font) => document.fonts.add(font));
    });
  }
  return fontPromise;
}

export function useVietnameseFont(): void {
  const [handle] = useState(() => delayRender("Loading Be Vietnam Pro fonts"));
  useEffect(() => {
    loadFonts()
      .then(() => continueRender(handle))
      .catch((err) => cancelRender(err));
  }, [handle]);
}
