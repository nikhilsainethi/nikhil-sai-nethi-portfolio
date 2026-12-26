import { National_Park } from "next/font/google";

/** The lettering of park signs. The walk and the plain page use it for everything. */
export const nationalPark = National_Park({
  subsets: ["latin"],
  variable: "--font-national-park",
  display: "swap",
  fallback: ["Avenir Next", "Trebuchet MS", "system-ui", "sans-serif"],
});
