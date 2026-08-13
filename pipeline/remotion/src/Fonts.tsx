import React from "react";
import { staticFile } from "remotion";

export const FontStyles: React.FC = () => (
  <style>{`
    @font-face {
      font-family: 'Instrument Serif';
      src: url('${staticFile("fonts/InstrumentSerif-Regular.ttf")}') format('truetype');
      font-weight: 400;
      font-style: normal;
    }
    @font-face {
      font-family: 'Instrument Serif';
      src: url('${staticFile("fonts/InstrumentSerif-Italic.ttf")}') format('truetype');
      font-weight: 400;
      font-style: italic;
    }
  `}</style>
);
