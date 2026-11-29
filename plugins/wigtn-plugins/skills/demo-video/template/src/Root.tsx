import React from "react";
import { Composition } from "remotion";
import { FPS, HEIGHT, WIDTH } from "./config";
import { assertCanvas } from "./core.mjs";
import { Demo, TOTAL } from "./Demo";
import type { ThemeName } from "./theme";

// The scenes are laid out in fixed 1920x1080 pixels; any other canvas fails here
// (when the composition is evaluated) instead of rendering a cropped film.
assertCanvas(WIDTH, HEIGHT);

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="Demo"
      component={Demo}
      durationInFrames={TOTAL}
      fps={FPS}
      width={WIDTH}
      height={HEIGHT}
      defaultProps={{ theme: "dark" as ThemeName }}
    />
  );
};
