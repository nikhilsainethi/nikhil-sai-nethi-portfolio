import { PlainPage } from "@/components/plain/PlainPage";
import { nationalPark } from "@/lib/fonts";
import { createPageMetadata } from "@/lib/site";

export const metadata = createPageMetadata({
  title: "Experience",
  description:
    "Nikhil Sai Nethi's whole career on one page: AI infrastructure at Google, and before that Moody’s, Verisk, Nokia and two degrees. Case studies, toolkit, certifications and contact.",
  path: "/experience/",
});

export default function Page() {
  return (
    <div className={nationalPark.variable}>
      <PlainPage />
    </div>
  );
}
