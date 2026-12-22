import { EMBED_SCRIPT_PATH } from "./embed-address";


export const INSTALL_SCRIPT_PATH = EMBED_SCRIPT_PATH;


export const CENTER_ATTRIBUTE = "data-mindsay-aide";


export const BLOC_ATTRIBUTE = "data-mindsay-bloc";


export function scriptUrlOf(origin: string): string {
  return `${origin}${INSTALL_SCRIPT_PATH}`;
}


export function installCode(centerId: string, scriptUrl: string): string {
  return [
    `<div ${CENTER_ATTRIBUTE}="${centerId}"></div>`,
    `<script async src="${scriptUrl}"></script>`,
  ].join("\n");
}


export const VIDEO_FRAME_ORIGINS: readonly string[] = [
  "https://www.youtube-nocookie.com",
  "https://player.vimeo.com",
  "https://www.loom.com",
  "https://jam.dev",
  "https://fast.wistia.net",
  "https://play.vidyard.com",
  "https://drive.google.com",
  "https://www.dailymotion.com",
];


export function cspLine(origin: string): string {
  return [
    `script-src ${origin}`,
    `connect-src ${origin}`,
    `style-src ${origin}`,
    `img-src ${origin} data: https:`,
    `font-src ${origin}`,
    `frame-src ${[origin, ...VIDEO_FRAME_ORIGINS].join(" ")}`,
  ]
    .map((directive) => `${directive};`)
    .join(" ");
}
