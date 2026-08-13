import React from "react";
import { useCurrentFrame, interpolate, spring, useVideoConfig } from "remotion";
import { CaptionWord } from "../brandTypes";
import { Brand } from "../brandTypes";

// Groups words into caption "lines" of up to N words so the karaoke
// display never shows more than a short readable phrase at once.
const chunk = (words: CaptionWord[], size: number): CaptionWord[][] => {
  const out: CaptionWord[][] = [];
  for (let i = 0; i < words.length; i += size) {
    out.push(words.slice(i, i + size));
  }
  return out;
};

export const Captions: React.FC<{
  words: CaptionWord[];
  beatStart: number;
  fps: number;
  brand: Brand;
  emphasize?: string[];
  kicker: string;
}> = ({ words, beatStart, fps, brand, emphasize = [], kicker }) => {
  const frame = useCurrentFrame();
  const tSec = beatStart + frame / fps;

  const groups = chunk(words, 5);
  const activeGroup =
    groups.find((g) => tSec >= g[0].start && tSec <= g[g.length - 1].end + 0.35) ??
    groups.find((g) => tSec < g[0].start) ??
    groups[groups.length - 1];

  if (!activeGroup) return null;

  const groupStartFrame = Math.round(activeGroup[0].start * fps) - Math.round(beatStart * fps);
  const pop = spring({
    frame: frame - groupStartFrame,
    fps,
    config: { damping: 200, stiffness: 220, mass: 0.5 },
  });

  return (
    <div
      style={{
        position: "absolute",
        left: 64,
        right: 64,
        bottom: 260,
        display: "flex",
        flexDirection: "column",
        alignItems: "flex-start",
        gap: 18,
      }}
    >
      <div
        style={{
          fontFamily: "Instrument Serif",
          fontSize: 34,
          letterSpacing: 4,
          textTransform: "uppercase",
          color: brand.colors.bridle.hex,
          background: brand.colors.sagebrush.hex,
          padding: "10px 22px",
          borderRadius: 999,
          opacity: interpolate(pop, [0, 1], [0.7, 1]),
        }}
      >
        {kicker}
      </div>
      <div
        style={{
          background: `${brand.colors.bridle.hex}E6`,
          borderRadius: 28,
          padding: "28px 36px",
          transform: `translateY(${interpolate(pop, [0, 1], [16, 0])}px)`,
          opacity: interpolate(pop, [0, 1], [0, 1]),
        }}
      >
        <div
          style={{
            fontFamily: "Instrument Serif",
            fontSize: 64,
            lineHeight: 1.15,
            display: "flex",
            flexWrap: "wrap",
            gap: "0 16px",
          }}
        >
          {activeGroup.map((w, i) => {
            const isActive = tSec >= w.start && tSec <= w.end + 0.15;
            const isPast = tSec > w.end + 0.15;
            const isEmphasized = emphasize.includes(w.text.toLowerCase());
            const wordFrame = Math.round(w.start * fps) - Math.round(beatStart * fps);
            const wordPop = spring({
              frame: frame - wordFrame,
              fps,
              config: { damping: 200, stiffness: 300, mass: 0.4 },
            });
            const scale = isActive
              ? interpolate(wordPop, [0, 1], [0.85, isEmphasized ? 1.12 : 1.0])
              : 1;
            const color = isActive
              ? isEmphasized
                ? brand.colors.sagebrush.hex
                : brand.colors.homestead.hex
              : isPast
                ? `${brand.colors.homestead.hex}99`
                : `${brand.colors.homestead.hex}55`;
            return (
              <span
                key={i}
                style={{
                  color,
                  transform: `scale(${scale})`,
                  display: "inline-block",
                  transition: "none",
                  fontStyle: isEmphasized && isActive ? "italic" : "normal",
                }}
              >
                {w.text}
              </span>
            );
          })}
        </div>
      </div>
    </div>
  );
};
