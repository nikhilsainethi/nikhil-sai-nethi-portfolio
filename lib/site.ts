import type { Metadata } from "next";

export const repoName = "nikhil-sai-nethi-portfolio";
export const basePath = `/${repoName}`;
export const siteUrl = `https://nikhilsainethi.github.io/${repoName}/`;
export const siteName = "Nikhil Sai Nethi";
export const siteTitle = `${siteName} | Software Engineer, AI Infrastructure`;
export const siteDescription =
  "Nikhil Sai Nethi, Software Engineer, AI Infrastructure at Google. Walk through six places, from a college forest to a machine city, or read the whole story on one plain page.";

/** Shown when someone shares a link. `tools/share-card/build.sh` draws it. */
export const sharingPicture = {
  url: `${siteUrl}social-preview.jpg`,
  type: "image/jpeg",
  width: 1200,
  height: 630,
  alt: "Nikhil Sai Nethi, Software Engineer, AI Infrastructure at Google. An explorer with a yellow backpack walks out of a misty forest into a neon city.",
};

const isProduction = process.env.NODE_ENV === "production";

export function withBasePath(path: `/${string}`) {
  return isProduction ? `${basePath}${path}` : path;
}

export const resumePath = withBasePath("/nikhil-sai-nethi-resume.pdf");
export const heroPortraitPath = withBasePath("/images/nikhil-hero.jpg");

export type NavItem = {
  id: string;
  label: string;
  route: `/${string}`;
};

export const primaryNavItems: NavItem[] = [
  { id: "about", label: "About", route: "/#about" },
  { id: "experience", label: "Exp.", route: "/#experience" },
  { id: "projects", label: "Projects", route: "/#projects" },
  { id: "skills", label: "Skills", route: "/#skills" },
  { id: "contact", label: "Contact", route: "/#contact" },
];

export function createPageMetadata({
  title,
  description,
  path,
}: {
  title: string;
  description: string;
  path: "/" | `/${string}`;
}): Metadata {
  const sharedTitle = title.includes(siteName) ? title : `${title} | ${siteName}`;

  return {
    title,
    description,
    alternates: {
      canonical: path,
    },
    openGraph: {
      title: sharedTitle,
      description,
      url: path,
      siteName,
      locale: "en_US",
      type: "website",
      images: [sharingPicture],
    },
    twitter: {
      card: "summary_large_image",
      title: sharedTitle,
      description,
      images: [sharingPicture],
    },
  };
}
