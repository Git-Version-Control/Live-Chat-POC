"use client";
import { useEffect, useState } from "react";

export function TypingIndicator() {
  const [dots, setDots] = useState<string>("");

  useEffect(() => {
    const interval = setInterval(() => {
      setDots((prev) => {
        if (prev.length >= 3) return "";
        return prev + ".";
      });
    }, 400);

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex items-center gap-1 text-muted-foreground text-sm py-1 px-3 bg-muted rounded-full max-w-min">
      <span className="w-1 h-1 bg-current rounded-full animate-pulse"></span>
      <span className="w-1 h-1 bg-current rounded-full animate-pulse delay-150"></span>
      <span className="w-1 h-1 bg-current rounded-full animate-pulse delay-300"></span>
      <span className="ml-1">typing{dots}</span>
    </div>
  );
}
