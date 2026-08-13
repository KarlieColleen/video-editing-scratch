import React from "react";
import {
  AbsoluteFill,
  Sequence,
  Audio,
  staticFile,
  useVideoConfig,
} from "remotion";
import { FontStyles } from "./Fonts";
import { Captions } from "./components/Captions";
import { Card } from "./components/Card";
import { ZoomFootage } from "./components/ZoomFootage";
import brand from "./brand.json";
import storyboard from "./storyboard.json";
import { Storyboard, Brand } from "./brandTypes";

const sb = storyboard as Storyboard;
const brandData = brand as Brand;

export const VerticalEdit: React.FC = () => {
  const { fps } = useVideoConfig();

  return (
    <AbsoluteFill style={{ backgroundColor: brandData.colors.bridle.hex }}>
      <FontStyles />

      {sb.beats.map((beat) => {
        const from = Math.round(beat.compIn * fps);
        const durationInFrames = Math.round((beat.compOut - beat.compIn) * fps);

        if (beat.type === "footage") {
          const startFrom = Math.round(beat.srcIn * fps);
          const endAt = Math.round(beat.srcOut * fps);
          return (
            <Sequence key={beat.id} from={from} durationInFrames={durationInFrames} name={beat.id}>
              <AbsoluteFill>
                <ZoomFootage
                  src={sb.sourceVideo.replace("source/", "")}
                  startFrom={startFrom}
                  endAt={endAt}
                  beatCompIn={beat.compIn}
                  fps={fps}
                  zoom={beat.zoom}
                />
                <Captions
                  words={beat.captionWords}
                  beatStart={beat.compIn}
                  fps={fps}
                  brand={brandData}
                  emphasize={beat.emphasize}
                  kicker={beat.kicker}
                />
              </AbsoluteFill>
            </Sequence>
          );
        }

        return (
          <Sequence key={beat.id} from={from} durationInFrames={durationInFrames} name={beat.id}>
            <Card
              brand={brandData}
              bg={beat.bg}
              fg={beat.fg}
              kicker={beat.kicker}
              headline={beat.headline}
              headlineItalic={beat.headlineItalic}
              wordmark={beat.wordmark}
            />
          </Sequence>
        );
      })}

      {/* SFX: whoosh under the cutaway card, bigger swoosh under the outro card pop-up */}
      <Sequence from={Math.round(5.1 * fps) - 3} durationInFrames={Math.round(1.2 * fps)}>
        <Audio src={staticFile("sfx/whoosh.mp3")} volume={0.55} />
      </Sequence>
      <Sequence from={Math.round(11.53 * fps) - 4} durationInFrames={Math.round(1.2 * fps)}>
        <Audio src={staticFile("sfx/outro-swoosh.mp3")} volume={0.65} />
      </Sequence>

      {/* Music bed under the whole edit, low under narration */}
      <Audio src={staticFile("audio/music-bed.mp3")} volume={0.12} />
    </AbsoluteFill>
  );
};
