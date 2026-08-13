import React from "react";
import { Composition } from "remotion";
import { VerticalEdit } from "./VerticalEdit";
import storyboard from "./storyboard.json";
import { Storyboard } from "./brandTypes";

const sb = storyboard as Storyboard;

export const Root: React.FC = () => {
  return (
    <Composition
      id="VerticalEdit"
      component={VerticalEdit}
      durationInFrames={sb.durationFrames}
      fps={sb.fps}
      width={sb.canvas.width}
      height={sb.canvas.height}
    />
  );
};
