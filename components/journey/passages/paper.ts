/** Small pictures drawn once in the browser: the boarding pass, the notebook's pages and the leaves. */
import { CanvasTexture, LinearFilter, LinearMipmapLinearFilter, NoColorSpace } from "three";

type Draw = (pen: CanvasRenderingContext2D, width: number, height: number) => void;

export function drawn(width: number, height: number, draw: Draw) {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const pen = canvas.getContext("2d");
  if (pen) draw(pen, width, height);
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = NoColorSpace;
  texture.flipY = false;
  texture.generateMipmaps = true;
  texture.minFilter = LinearMipmapLinearFilter;
  texture.magFilter = LinearFilter;
  texture.anisotropy = 4;
  return texture;
}

/** The same numbers every time, so the pages look the same on every visit. */
function numbers(seed: number) {
  let value = seed;
  return () => {
    value = (value * 16807) % 2147483647;
    return value / 2147483647;
  };
}

const family = () => getComputedStyle(document.body).fontFamily || "sans-serif";

function bars(pen: CanvasRenderingContext2D, x: number, y: number, width: number, height: number, upright: boolean, next: () => number) {
  const long = upright ? height : width;
  for (let at = 0; at < long; ) {
    const thick = 2 + Math.floor(next() * 4) * 2;
    if (upright) pen.fillRect(x, y + at, width, Math.min(thick, long - at));
    else pen.fillRect(x + at, y, Math.min(thick, long - at), height);
    at += thick + 3 + Math.floor(next() * 3) * 2;
  }
}

/** Bangalore to the Bay Area. Printed along the phone's back, so it reads once the phone lies on its side. */
export const boardingPass = () =>
  drawn(1024, 512, (pen, width, height) => {
    const type = family();
    pen.fillStyle = "#f3ead6";
    pen.fillRect(0, 0, width, height);
    pen.fillStyle = "#c8452f";
    pen.fillRect(0, 0, width, 92);
    pen.fillStyle = "#fff8ea";
    pen.font = `700 44px ${type}`;
    pen.textBaseline = "middle";
    pen.fillText("Boarding pass", 44, 48);
    pen.fillStyle = "#23303a";
    pen.font = `500 26px ${type}`;
    pen.fillText("From", 44, 150);
    pen.fillText("To", 440, 150);
    pen.fillText("Passenger", 44, 330);
    pen.font = `800 70px ${type}`;
    pen.fillText("Bangalore", 40, 212);
    pen.fillText("Bay Area", 436, 212);
    pen.font = `700 44px ${type}`;
    pen.fillText("Nikhil Sai Nethi", 44, 380);
    // the plane that will really cross the sky
    pen.save();
    pen.translate(660, 400);
    pen.scale(1.5, 1.5);
    pen.fillStyle = "#c8452f";
    pen.beginPath();
    pen.moveTo(46, 0);
    pen.quadraticCurveTo(38, -6, 14, -6);
    pen.lineTo(-10, -38);
    pen.lineTo(-20, -38);
    pen.lineTo(-8, -6);
    pen.lineTo(-30, -6);
    pen.lineTo(-40, -18);
    pen.lineTo(-47, -18);
    pen.lineTo(-42, 0);
    pen.lineTo(-47, 18);
    pen.lineTo(-40, 18);
    pen.lineTo(-30, 6);
    pen.lineTo(-8, 6);
    pen.lineTo(-20, 38);
    pen.lineTo(-10, 38);
    pen.lineTo(14, 6);
    pen.quadraticCurveTo(38, 6, 46, 0);
    pen.fill();
    pen.restore();
    pen.strokeStyle = "rgba(35,48,58,.4)";
    pen.lineWidth = 4;
    pen.setLineDash([12, 12]);
    pen.beginPath();
    pen.moveTo(806, 92);
    pen.lineTo(806, height);
    pen.stroke();
    pen.setLineDash([]);
    pen.fillStyle = "#23303a";
    bars(pen, 850, 130, 124, 340, true, numbers(11));
  });

/** Four sheets in one picture: two pages of notes, and the two shipping labels they turn into. */
export const pages = () =>
  drawn(1024, 1280, (pen, width, height) => {
    const type = family();
    const w = width / 2;
    const h = height / 2;
    const next = numbers(29);
    for (const [column, dark] of [[0, "#2b3f63"], [1, "#3a3a44"]] as const) {
      const left = column * w;
      pen.fillStyle = "#f4eedd";
      pen.fillRect(left, 0, w, h);
      pen.strokeStyle = "rgba(90,130,170,.42)";
      pen.lineWidth = 2;
      for (let y = 74; y < h - 20; y += 38) {
        pen.beginPath();
        pen.moveTo(left, y);
        pen.lineTo(left + w, y);
        pen.stroke();
      }
      pen.strokeStyle = "rgba(205,70,60,.5)";
      pen.beginPath();
      pen.moveTo(left + 66, 0);
      pen.lineTo(left + 66, h);
      pen.stroke();
      pen.strokeStyle = dark;
      pen.lineWidth = 3.4;
      pen.lineCap = "round";
      for (let line = 0; line < 13; line += 1) {
        const y = 66 + line * 38;
        if (line === 4 || line === 9) continue;
        const end = left + w - 40 - next() * 170;
        for (let x = left + 84; x < end; ) {
          const word = 26 + next() * 62;
          pen.beginPath();
          pen.moveTo(x, y - 6);
          for (let i = 0; i < word; i += 7) pen.quadraticCurveTo(x + i + 2, y - 8 - next() * 17, x + i + 7, y - 6 + next() * 4);
          pen.stroke();
          x += word + 15;
        }
      }
    }
    for (const [column, title] of [[0, "To the cloud"], [1, "This way up"]] as const) {
      const left = column * w;
      pen.fillStyle = column ? "#e7dcc2" : "#f1ece2";
      pen.fillRect(left, h, w, h);
      pen.strokeStyle = "#1d2229";
      pen.lineWidth = 8;
      pen.strokeRect(left + 30, h + 30, w - 60, h - 60);
      pen.fillStyle = "#1d2229";
      pen.textBaseline = "middle";
      pen.font = `800 58px ${type}`;
      pen.fillText(title, left + 58, h + 110);
      pen.fillRect(left + 30, h + 168, w - 60, 8);
      pen.font = `600 36px ${type}`;
      pen.fillText("Boston harbor", left + 58, h + 226);
      bars(pen, left + 58, h + 290, w - 150, 150, false, next);
      pen.fillStyle = "#c8452f";
      for (const x of [110, 220]) {
        pen.beginPath();
        pen.moveTo(left + x, h + 480);
        pen.lineTo(left + x + 44, h + 530);
        pen.lineTo(left + x + 16, h + 530);
        pen.lineTo(left + x + 16, h + 582);
        pen.lineTo(left + x - 16, h + 582);
        pen.lineTo(left + x - 16, h + 530);
        pen.lineTo(left + x - 44, h + 530);
        pen.fill();
      }
    }
  });

/** A maple leaf: white on nothing, with its veins darker, to be coloured by the shader. */
export const mapleLeaf = () =>
  drawn(256, 256, (pen, width) => {
    pen.translate(width / 2, width / 2 - 6);
    pen.scale(1.18, 1.18);
    // the right half, tip to stem, then mirrored
    const half = [[0, -96], [12, -66], [28, -76], [25, -36], [52, -58], [57, -42], [88, -46], [74, -18], [84, -6], [44, 22], [48, 38], [8, 32], [5, 40]];
    pen.beginPath();
    half.forEach(([x, y], i) => (i ? pen.lineTo(x, y) : pen.moveTo(x, y)));
    [...half].reverse().forEach(([x, y]) => pen.lineTo(-x, y));
    pen.closePath();
    pen.fillStyle = "#fff";
    pen.strokeStyle = "#fff";
    pen.lineWidth = 6;
    pen.lineJoin = "round";
    pen.fill();
    pen.stroke();
    pen.lineWidth = 7;
    pen.beginPath();
    pen.moveTo(0, 36);
    pen.quadraticCurveTo(3, 66, 12, 92);
    pen.stroke();
    pen.strokeStyle = "rgba(120,120,120,.9)";
    pen.lineWidth = 3;
    for (const [x, y] of [[0, -84], [72, -38], [-72, -38], [44, 26], [-44, 26]]) {
      pen.beginPath();
      pen.moveTo(0, 32);
      pen.lineTo(x, y);
      pen.stroke();
    }
  });
