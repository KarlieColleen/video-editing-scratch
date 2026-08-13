export type ColorKey =
  | "bridle"
  | "pinecroft"
  | "saddlewood"
  | "sagebrush"
  | "linen"
  | "homestead";

export type Brand = {
  name: string;
  logoWordmark: string;
  monogram: string;
  font: {
    family: string;
    files: { regular: string; italic: string };
  };
  colors: Record<ColorKey, { hex: string; role: string }>;
};

export type CaptionWord = {
  text: string;
  start: number;
  end: number;
};

export type ZoomEmphasis = {
  // all in composition-absolute seconds, same timeline as captionWords
  rampInStart: number;
  holdStart: number;
  holdEnd: number;
  rampOutEnd: number;
  scale?: number;
};

export type FootageBeat = {
  id: string;
  type: "footage";
  srcIn: number;
  srcOut: number;
  compIn: number;
  compOut: number;
  captionWords: CaptionWord[];
  kicker: string;
  emphasize?: string[];
  zoom?: ZoomEmphasis;
};

export type CardBeat = {
  id: string;
  type: "card";
  compIn: number;
  compOut: number;
  bg: ColorKey;
  fg: ColorKey;
  kicker: string;
  headline: string;
  headlineItalic?: boolean;
  wordmark?: string;
  sfxPrompt?: string;
};

export type Beat = FootageBeat | CardBeat;

export type Storyboard = {
  fps: number;
  canvas: { width: number; height: number; ratio: string };
  sourceVideo: string;
  beats: Beat[];
  durationSeconds: number;
  durationFrames: number;
};
