import React from "react";
import {
  AbsoluteFill,
  Sequence,
  OffthreadVideo,
  Audio,
  staticFile,
  useVideoConfig,
} from "remotion";
import { FontStyles } from "./Fonts";
import { Captions } from "./components/Captions";
import { Card } from "./components/Card";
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
                <OffthreadVideo
                  src={staticFile(sb.sourceVideo.replace("source/", ""))}
                  startFrom={startFrom}
                  endAt={endAt}
                  style={{
                    width: "100%",
                    height: "100%",
                    objectFit: "cover",
                    // punchier grade: crush the black floor a touch, lift contrast/saturation
                    filter: "contrast(1.22) brightness(0.96) saturate(1.06)",
                  }}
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

      {/* SFX: whoosh under the cutaway card, camera shutter under the outro card */}
      <Sequence from={Math.round(5.1 * fps) - 3} durationInFrames={Math.round(1.2 * fps)}>
        <Audio src={staticFile("sfx/whoosh.mp3")} volume={0.55} />
      </Sequence>
      <Sequence from={Math.round(11.53 * fps)} durationInFrames={Math.round(1.0 * fps)}>
        <Audio src={staticFile("sfx/camera-shutter.mp3")} volume={0.7} />
      </Sequence>

      {/* Music bed under the whole edit, low under narration */}
      <Audio src={staticFile("audio/music-bed.mp3")} volume={0.12} />
    </AbsoluteFill>
  );
};
