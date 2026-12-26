"use client";

import { useEffect, useRef } from "react";
import styles from "./panels.module.css";

type PanelProps = {
  title: string;
  open: boolean;
  onClose: () => void;
  /** Set when this was opened from another panel. */
  onBack?: () => void;
  /** Room for a lab. */
  wide?: boolean;
  style?: React.CSSProperties;
  children: React.ReactNode;
};

/** The browser's own dialog keeps focus inside and gives it back. The page behind stays where it is. */
export function useDialog(open: boolean) {
  const dialog = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const element = dialog.current;
    if (!element || !open) return;
    const root = document.documentElement;
    const overflow = root.style.overflow;
    element.showModal();
    root.style.overflow = "hidden";
    return () => {
      root.style.overflow = overflow;
      element.close();
    };
  }, [open]);
  return dialog;
}

/** What an object in the picture opens. */
export function Panel({ title, open, onClose, onBack, wide = false, style, children }: PanelProps) {
  const dialog = useDialog(open);
  const heading = useRef<HTMLHeadingElement>(null);
  const shown = useRef<string | null>(null);

  // One panel leading to another: start at the top, with the keyboard there too.
  useEffect(() => {
    if (open && shown.current && shown.current !== title) {
      dialog.current?.scrollTo?.({ top: 0 });
      heading.current?.focus();
    }
    shown.current = open ? title : null;
  }, [dialog, open, title]);

  return (
    <dialog
      ref={dialog}
      className={styles.panel}
      data-wide={wide || undefined}
      style={style}
      aria-label={title}
      onCancel={(event) => {
        event.preventDefault();
        onClose();
      }}
      onClick={(event) => {
        if (event.target === dialog.current) onClose(); // outside the panel's content
      }}
    >
      <div className={styles.body}>
        <div className={styles.top}>
          <h2 ref={heading} tabIndex={-1}>
            {title}
          </h2>
          {onBack && (
            <button type="button" onClick={onBack}>
              Back
            </button>
          )}
          <button type="button" onClick={onClose}>
            Close
          </button>
        </div>
        {open && children}
      </div>
    </dialog>
  );
}
