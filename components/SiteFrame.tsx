"use client";

import { usePathname } from "next/navigation";
import { InfrastructureShell } from "@/components/infrastructure/InfrastructureShell";

/** The walk and the plain page bring their own headers. Every other page keeps the site's. */
export function SiteFrame({ children }: { children: React.ReactNode }) {
  const pathname = usePathname()?.replace(/\/+$/, "") ?? "";
  if (pathname === "" || pathname === "/experience") return children;
  return <InfrastructureShell>{children}</InfrastructureShell>;
}
