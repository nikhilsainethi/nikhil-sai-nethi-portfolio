"use client";

import { applyThemeMode, getNextThemeMode, parseThemeMode } from "@/lib/theme";

/** Light or dark. The choice is remembered, and the early script in the layout applies it before the first paint. */
export function ThemeButton({ className }: { className?: string }) {
  const change = () => {
    const root = document.documentElement;
    const theme = getNextThemeMode(parseThemeMode(root.dataset.mode));
    try {
      applyThemeMode({ root, storage: window.localStorage, theme });
    } catch {
      root.dataset.mode = theme; // storage is off: it still changes for now
    }
  };
  return (
    <button type="button" className={className} onClick={change}>
      Light or dark
    </button>
  );
}
