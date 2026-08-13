import React from "react";
import { OffthreadVideo, staticFile, useCurrentFrame, interpolate } from "remotion";
import { ZoomEmphasis } from "../brandTypes";

export const ZoomFootage: React.FC<{
  src: string;
  startFrom: number;
  endAt: number;
  beatCompIn: number;
  fps: number;
  zoom?: ZoomEmphasis;
}> = ({ src, startFrom, endAt, beatCompIn, fps, zoom }) => {
  const frame = useCurrentFrame();
  const peak = zoom?.scale ?? 1.1;

  const scale = zoom
    ? interpolate(
        frame,
        [
          Math.round((zoom.rampInStart - beatCompIn) * fps),
          Math.round((zoom.holdStart - beatCompIn) * fps),
          Math.round((zoom.holdEnd - beatCompIn) * fps),
          Math.round((zoom.rampOutEnd - beatCompIn) * fps),
        ],
        [1, peak, peak, 1],
        { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
      )
    : 1;

  return (
    <div style={{ width: "100%", height: "100%", overflow: "hidden" }}>
      <OffthreadVideo
        src={staticFile(src)}
        startFrom={startFrom}
        endAt={endAt}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale})`,
          transformOrigin: "center center",
          filter: "contrast(1.22) brightness(0.96) saturate(1.06)",
        }}
      />
    </div>
  );
};
