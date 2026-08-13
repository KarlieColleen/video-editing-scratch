import React from "react";
import { AbsoluteFill, useCurrentFrame, interpolate, spring, useVideoConfig } from "remotion";
import { Brand, ColorKey } from "../brandTypes";

export const Card: React.FC<{
  brand: Brand;
  bg: ColorKey;
  fg: ColorKey;
  kicker: string;
  headline: string;
  headlineItalic?: boolean;
  wordmark?: string;
}> = ({ brand, bg, fg, kicker, headline, headlineItalic, wordmark }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 200, stiffness: 180, mass: 0.6 } });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: brand.colors[bg].hex,
        alignItems: "center",
        justifyContent: "center",
        padding: 96,
      }}
    >
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 40,
          opacity: interpolate(enter, [0, 1], [0, 1]),
          transform: `scale(${interpolate(enter, [0, 1], [0.92, 1])})`,
        }}
      >
        <div
          style={{
            fontFamily: "Instrument Serif",
            fontSize: 32,
            letterSpacing: 6,
            textTransform: "uppercase",
            color: brand.colors[fg].hex,
            opacity: 0.85,
          }}
        >
          {kicker}
        </div>
        <div
          style={{
            fontFamily: "Instrument Serif",
            fontStyle: headlineItalic ? "italic" : "normal",
            fontSize: 84,
            lineHeight: 1.2,
            textAlign: "center",
            color: brand.colors[fg].hex,
            whiteSpace: "pre-line",
          }}
        >
          {headline}
        </div>
        {wordmark ? (
          <div
            style={{
              marginTop: 24,
              fontFamily: "Instrument Serif",
              fontSize: 36,
              letterSpacing: 8,
              textTransform: "uppercase",
              color: brand.colors[fg].hex,
              opacity: 0.9,
            }}
          >
            {wordmark}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};
