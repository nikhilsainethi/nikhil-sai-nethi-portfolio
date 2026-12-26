import { existsSync, readFileSync, statSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { createPageMetadata, sharingPicture, siteDescription, siteTitle, siteUrl } from "./site";

const page = createPageMetadata({ title: "Experience", description: "One page.", path: "/experience/" });
const file = `public/${sharingPicture.url.slice(siteUrl.length)}`;

/** Width and height, from the picture's own header. */
function sizeOf(jpeg: Buffer) {
  let at = 2;
  while (at < jpeg.length) {
    const marker = jpeg[at + 1];
    if (marker >= 0xc0 && marker <= 0xc2) return [jpeg.readUInt16BE(at + 7), jpeg.readUInt16BE(at + 5)];
    at += 2 + jpeg.readUInt16BE(at + 2);
  }
  throw new Error("not a JPEG");
}

describe("what a shared link shows", () => {
  it("has a picture that exists, in the size it says", () => {
    expect(sharingPicture.url).toMatch(/^https:/);
    expect(existsSync(file)).toBe(true);
    expect(sizeOf(readFileSync(file))).toEqual([sharingPicture.width, sharingPicture.height]);
  });

  it("is small enough for chat apps, which skip heavy pictures", () => {
    expect(statSync(file).size).toBeLessThan(300_000);
  });

  it("is on every page, with a large picture and the site's name", () => {
    expect(page.openGraph).toMatchObject({
      title: "Experience | Nikhil Sai Nethi",
      images: [sharingPicture],
      siteName: "Nikhil Sai Nethi",
      type: "website",
      url: "/experience/",
    });
    expect(page.twitter).toMatchObject({ card: "summary_large_image", images: [sharingPicture] });
  });

  it("names the current role only", () => {
    const words = [siteTitle, siteDescription, sharingPicture.alt, readFileSync("tools/share-card/card.html", "utf8")];
    for (const text of words) {
      expect(text).toMatch(/Software Engineer,(<br \/>)?\s?AI Infrastructure/);
      expect(text).not.toMatch(/Platform Infrastructure|UHM/i);
    }
  });
});
