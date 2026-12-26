import { Journey } from "@/components/journey/Journey";
import { nationalPark } from "@/lib/fonts";
import { createPageMetadata, siteDescription, siteTitle } from "@/lib/site";

export const metadata = createPageMetadata({
  title: siteTitle,
  description: siteDescription,
  path: "/",
});

export default function Home() {
  return (
    <div className={nationalPark.variable}>
      <Journey />
    </div>
  );
}
