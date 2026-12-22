import React from "react";

interface JatayuLogoProps {
  className?: string;
  variant?: "full" | "compact" | "icon" | "animated";
  size?: "sm" | "md" | "lg" | "xl";
  light?: boolean;
}

export function JatayuLogo({
  className = "",
  variant = "compact",
  size = "md",
  light = false,
}: JatayuLogoProps) {
  const sizeMap = {
    sm: { icon: 24, text: "text-base", sub: "text-[9px]" },
    md: { icon: 32, text: "text-lg", sub: "text-[10px]" },
    lg: { icon: 42, text: "text-2xl", sub: "text-xs" },
    xl: { icon: 56, text: "text-3xl", sub: "text-sm" },
  };

  const currentSize = sizeMap[size];

  // Original JATAYU Mark: Abstract stylized Wing & Curiosity Portal Diver
  const Mark = (
    <svg
      width={currentSize.icon}
      height={currentSize.icon}
      viewBox="0 0 48 48"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={`shrink-0 ${variant === "animated" ? "animate-float-gentle" : ""}`}
    >
      {/* Outer portal ring */}
      <circle
        cx="24"
        cy="24"
        r="22"
        stroke={light ? "#F5EBDD" : "#191516"}
        strokeWidth="2.5"
        strokeDasharray="3 3"
        fill={light ? "rgba(245,235,221,0.06)" : "#FAF4EA"}
      />
      {/* Abstract stylized ascending bird wing / portal arch */}
      <path
        d="M12 28C14 18 22 12 34 11C36 18 32 26 22 30C16 32 13 30 12 28Z"
        fill="#E9A0C9"
        stroke={light ? "#F5EBDD" : "#191516"}
        strokeWidth="2.5"
        strokeLinejoin="round"
      />
      {/* Secondary wing layer / feather plume */}
      <path
        d="M16 26C18 19 24 15 31 15C29 21 24 25 18 27C17 27 16 26 16 26Z"
        fill={light ? "#191516" : "#FFFFFF"}
        stroke={light ? "#F5EBDD" : "#191516"}
        strokeWidth="2"
      />
      {/* Knowledge beacon / portal spark */}
      <circle
        cx="34"
        cy="11"
        r="3"
        fill="#191516"
        stroke={light ? "#F5EBDD" : "#191516"}
        strokeWidth="1.5"
      />
      {/* Interconnected research discovery star */}
      <path
        d="M33 34L35 30L39 32L36 35L38 39L34 37L32 40L32 36L28 35L32 33Z"
        fill="#E9A0C9"
        stroke={light ? "#F5EBDD" : "#191516"}
        strokeWidth="1.5"
      />
      {/* Dynamic trajectory line */}
      <path
        d="M10 36C15 35 20 37 26 35"
        stroke={light ? "#E9A0C9" : "#191516"}
        strokeWidth="2"
        strokeLinecap="round"
      />
    </svg>
  );

  if (variant === "icon") {
    return <div className={`inline-flex items-center justify-center ${className}`}>{Mark}</div>;
  }

  return (
    <div className={`inline-flex items-center gap-2.5 ${className}`}>
      {Mark}
      <div className="flex flex-col leading-none">
        <span
          className={`font-heading font-extrabold tracking-tight ${currentSize.text} ${
            light ? "text-cream" : "text-ink"
          }`}
        >
          JATAYU
        </span>
        {variant === "full" && (
          <span
            className={`font-serif italic font-normal tracking-wide mt-0.5 ${currentSize.sub} ${
              light ? "text-cream/70" : "text-ink-muted"
            }`}
          >
            Discover possibilities
          </span>
        )}
      </div>
    </div>
  );
}

