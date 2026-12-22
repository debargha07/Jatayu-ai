"use client";

import React, { useState } from "react";
import { motion, useMotionValue, useSpring, useTransform } from "framer-motion";
import { FileText, Sparkles, CheckCircle2, Layers } from "lucide-react";

const DECK_SPRING = { type: "spring" as const, stiffness: 260, damping: 24 };

type CardId = "blueprint" | "extraction" | "source";

interface SlotTransform {
  x: number;
  y: number;
  rotate: number;
  scale: number;
  zIndex: number;
}

const REST_SLOTS: Record<0 | 1 | 2, SlotTransform> = {
  0: { x: 0, y: 0, rotate: 0, scale: 1, zIndex: 30 },
  1: { x: -10, y: -14, rotate: -2, scale: 0.98, zIndex: 20 },
  2: { x: 14, y: -28, rotate: 3, scale: 0.96, zIndex: 10 },
};

const HOVER_SLOTS: Record<0 | 1 | 2, SlotTransform> = {
  0: { x: 0, y: 6, rotate: 0, scale: 1.015, zIndex: 30 },
  1: { x: -20, y: -26, rotate: -3.5, scale: 0.99, zIndex: 20 },
  2: { x: 24, y: -48, rotate: 5, scale: 0.97, zIndex: 10 },
};

export function KineticResearchDossier() {
  // Deck order: index 0 is front hero card, 1 is middle, 2 is back
  const [order, setOrder] = useState<[CardId, CardId, CardId]>([
    "blueprint",
    "extraction",
    "source",
  ]);
  const [isHovered, setIsHovered] = useState(false);

  // Subtle GPU-composited 3D tilt following cursor
  const mouseX = useMotionValue(0);
  const mouseY = useMotionValue(0);
  const smoothX = useSpring(mouseX, { stiffness: 260, damping: 24 });
  const smoothY = useSpring(mouseY, { stiffness: 260, damping: 24 });
  const rotateY = useTransform(smoothX, [-0.5, 0.5], [-4.5, 4.5]);
  const rotateX = useTransform(smoothY, [-0.5, 0.5], [4.5, -4.5]);

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const nx = (e.clientX - rect.left) / Math.max(rect.width, 1) - 0.5;
    const ny = (e.clientY - rect.top) / Math.max(rect.height, 1) - 0.5;
    mouseX.set(nx);
    mouseY.set(ny);
  };

  const handleMouseLeave = () => {
    setIsHovered(false);
    mouseX.set(0);
    mouseY.set(0);
  };

  // Cycle front card smoothly to the back of the deck
  const handleShuffle = () => {
    setOrder(([front, middle, back]) => [middle, back, front]);
  };

  const renderCardContent = (id: CardId, isFront: boolean) => {
    if (id === "source") {
      return (
        <div className="rounded-[20px] bg-[#F6E2E7] border border-[#241B1D] p-5 sm:p-6 shadow-[6px_6px_0px_rgba(36,27,29,0.08)] flex flex-col justify-between min-h-[272px]">
          {/* Header Bar */}
          <div>
            <div className="flex items-center justify-between gap-2 pb-3 border-b border-[#241B1D]/20">
              <div className="flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-[#A44D68]" />
                <span className="font-mono text-[11px] font-bold tracking-wider text-[#241B1D] uppercase">
                  OPENALEX · VERIFIED
                </span>
              </div>
              <span className="font-mono text-[10px] font-bold text-[#A44D68] px-2 py-0.5 rounded-full bg-white/80 border border-[#241B1D]">
                03 · SOURCES
              </span>
            </div>

            {/* Active 1.5px Progress Sweep Divider */}
            <div className="relative h-[1.5px] w-full overflow-hidden -mt-[1.5px]">
              {isFront && (
                <motion.div
                  className="h-full w-1/3 bg-[#A44D68]"
                  animate={{ x: ["-100%", "360%"] }}
                  transition={{ duration: 4, repeat: Infinity, ease: "easeInOut" }}
                />
              )}
            </div>
          </div>

          {/* Geometric Citation Waveform Bars */}
          <div className="py-5 space-y-3">
            <div className="flex items-end gap-1.5 h-10 px-1">
              {[42, 74, 58, 92, 65, 84, 48, 96, 70, 52, 80, 62].map((h, i) => (
                <motion.div
                  key={i}
                  className={`flex-1 rounded-full border border-[#241B1D]/70 ${
                    i % 3 === 1 ? "bg-[#A44D68]" : "bg-white"
                  }`}
                  style={{ height: `${h}%` }}
                  animate={isFront ? { scaleY: [1, 0.82, 1] } : undefined}
                  transition={{
                    duration: 2.8,
                    repeat: Infinity,
                    ease: "easeInOut",
                    delay: i * 0.12,
                  }}
                />
              ))}
            </div>

            <div className="space-y-2 pt-2">
              <div className="flex items-center justify-between text-xs bg-white/85 rounded-xl border border-[#241B1D] px-3.5 py-2.5">
                <span className="font-sans font-semibold text-[#241B1D]">
                  Federated Registries
                </span>
                <span className="font-mono text-[11px] font-bold text-[#A44D68]">
                  arXiv · PubMed · Crossref
                </span>
              </div>
              <div className="flex items-center justify-between text-xs bg-white/85 rounded-xl border border-[#241B1D] px-3.5 py-2.5">
                <span className="font-sans font-semibold text-[#241B1D]">
                  DOI Provenance
                </span>
                <span className="font-mono text-[10px] font-bold px-2 py-0.5 rounded-full bg-[#241B1D] text-[#FDF8F6]">
                  100% Verified
                </span>
              </div>
            </div>
          </div>
        </div>
      );
    }

    if (id === "extraction") {
      return (
        <div className="rounded-[20px] bg-[#FDF8F6] border border-[#241B1D] p-5 sm:p-6 shadow-[6px_6px_0px_rgba(36,27,29,0.08)] flex flex-col justify-between min-h-[272px]">
          <div>
            <div className="flex items-center justify-between gap-2 pb-3 border-b border-[#241B1D]/20">
              <div className="flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-[#A44D68]" />
                <span className="font-mono text-[11px] font-bold tracking-wider text-[#241B1D] uppercase">
                  GAP EXTRACTION · 02
                </span>
              </div>
              <span className="font-mono text-[10px] font-bold text-[#241B1D] px-2 py-0.5 rounded-full bg-[#F4DCE2] border border-[#241B1D]">
                12 Gap Classes
              </span>
            </div>

            {/* Active 1.5px Progress Sweep Divider */}
            <div className="relative h-[1.5px] w-full overflow-hidden -mt-[1.5px]">
              {isFront && (
                <motion.div
                  className="h-full w-1/3 bg-[#A44D68]"
                  animate={{ x: ["-100%", "360%"] }}
                  transition={{ duration: 4, repeat: Infinity, ease: "easeInOut" }}
                />
              )}
            </div>
          </div>

          {/* Minimal Abstract Methodology Bars with Plum Accent Scan */}
          <div className="py-5 space-y-3.5">
            <div className="relative rounded-xl bg-white border border-[#241B1D] p-3.5 space-y-2.5 overflow-hidden">
              <motion.div
                className="absolute inset-y-0 w-10 bg-[#F4DCE2]/80 pointer-events-none border-r-[1.5px] border-[#A44D68]"
                animate={{ x: ["-150%", "950%"] }}
                transition={{ duration: 4, repeat: Infinity, ease: "easeInOut" }}
              />
              <div className="relative z-10 h-2.5 w-4/5 rounded-full bg-[#241B1D]/15" />
              <div className="relative z-10 flex items-center gap-2">
                <div className="h-2.5 w-2/5 rounded-full bg-[#241B1D]/15" />
                <div className="h-2.5 w-1/3 rounded-full bg-[#A44D68]/75" />
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs bg-white rounded-xl border border-[#241B1D] px-3.5 py-2.5">
                <span className="font-sans font-semibold text-[#241B1D]">
                  Dimensions Parsed
                </span>
                <span className="font-mono text-[11px] font-bold text-[#241B1D]">
                  17 Scientific Fields
                </span>
              </div>
              <div className="flex items-center justify-between text-xs bg-white rounded-xl border border-[#241B1D] px-3.5 py-2.5">
                <span className="font-sans font-semibold text-[#241B1D]">
                  Evidence Signal
                </span>
                <span className="font-mono text-[10px] font-bold px-2.5 py-0.5 rounded-full bg-[#F4DCE2] text-[#A44D68] border border-[#A44D68]/40">
                  Limitation Anchored
                </span>
              </div>
            </div>
          </div>
        </div>
      );
    }

    // Front Hero Card: Structured Blueprint
    return (
      <div className="rounded-[20px] bg-white border-[1.5px] border-[#241B1D] p-5 sm:p-6 shadow-[6px_6px_0px_rgba(36,27,29,0.08)] flex flex-col justify-between min-h-[272px]">
        {/* Header Bar */}
        <div>
          <div className="flex items-center justify-between gap-2 pb-3 border-b border-[#241B1D]/20">
            <div className="flex items-center gap-2">
              <span className="relative flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-[#A44D68] opacity-75" />
                <span className="relative inline-flex rounded-full h-2 w-2 bg-[#A44D68]" />
              </span>
              <span className="font-mono text-[11px] font-bold tracking-wider text-[#241B1D] uppercase">
                SYNTHESIS BLUEPRINT · 01
              </span>
            </div>

            <span className="font-mono text-[10px] font-bold text-[#241B1D]/65">
              Click to cycle
            </span>
          </div>

          {/* Single Ultra-Thin 1.5px Plum Progress Sweep Across Divider */}
          <div className="relative h-[1.5px] w-full overflow-hidden -mt-[1.5px]">
            {isFront && (
              <motion.div
                className="h-full w-1/3 bg-[#A44D68]"
                animate={{ x: ["-100%", "360%"] }}
                transition={{ duration: 4, repeat: Infinity, ease: "easeInOut" }}
              />
            )}
          </div>
        </div>

        {/* 3 Spacious Metric / Node Rows */}
        <div className="pt-4 space-y-2.5">
          {/* Row 1 */}
          <div className="flex items-center justify-between gap-3 rounded-xl bg-[#FDF8F6] border border-[#241B1D] px-3.5 py-3">
            <div className="flex items-center gap-2.5 min-w-0">
              <div className="w-7 h-7 rounded-lg bg-white border border-[#241B1D] flex items-center justify-center shrink-0">
                <FileText className="w-3.5 h-3.5 text-[#241B1D]" />
              </div>
              <span className="font-sans font-semibold text-xs sm:text-[13px] text-[#241B1D] truncate">
                Corpus Parsed
              </span>
            </div>
            <span className="font-mono text-xs font-bold text-[#241B1D] shrink-0">
              24 Full-Text PDFs
            </span>
          </div>

          {/* Row 2 */}
          <div className="flex items-center justify-between gap-3 rounded-xl bg-[#FDF8F6] border border-[#241B1D] px-3.5 py-3">
            <div className="flex items-center gap-2.5 min-w-0">
              <div className="w-7 h-7 rounded-lg bg-[#F4DCE2] border border-[#241B1D] flex items-center justify-center shrink-0">
                <Sparkles className="w-3.5 h-3.5 text-[#A44D68]" />
              </div>
              <span className="font-sans font-semibold text-xs sm:text-[13px] text-[#241B1D] truncate">
                Substantiated Gap
              </span>
            </div>
            <span className="font-mono text-[11px] font-bold px-2.5 py-1 rounded-full bg-[#F4DCE2] text-[#A44D68] border border-[#A44D68]/35 shrink-0">
              Cross-Modal Calibration
            </span>
          </div>

          {/* Row 3 */}
          <div className="flex items-center justify-between gap-3 rounded-xl bg-[#FDF8F6] border border-[#241B1D] px-3.5 py-3">
            <div className="flex items-center gap-2.5 min-w-0">
              <div className="w-7 h-7 rounded-lg bg-white border border-[#241B1D] flex items-center justify-center shrink-0">
                <CheckCircle2 className="w-3.5 h-3.5 text-[#A44D68]" />
              </div>
              <span className="font-sans font-semibold text-xs sm:text-[13px] text-[#241B1D] truncate">
                Output Status
              </span>
            </div>
            <span className="font-mono text-[11px] font-bold px-2.5 py-1 rounded-full bg-[#241B1D] text-[#FDF8F6] shrink-0">
              Ready to Export
            </span>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div
      className="relative w-full max-w-[440px] mx-auto lg:ml-auto lg:mr-0 pt-10 pb-4 select-none"
      style={{ perspective: 1000 }}
      onMouseEnter={() => setIsHovered(true)}
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
    >
      {/* 3D Tilting Stack Stage */}
      <motion.div
        style={{ rotateX, rotateY, transformStyle: "preserve-3d" }}
        onClick={handleShuffle}
        role="button"
        tabIndex={0}
        aria-label="Cycle research synthesis cards"
        onKeyDown={(e) => {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            handleShuffle();
          }
        }}
        className="relative w-full min-h-[285px] cursor-pointer focus:outline-none"
      >
        {(["source", "extraction", "blueprint"] as CardId[]).map((cardId, idx) => {
          const slotIndex = order.indexOf(cardId) as 0 | 1 | 2;
          const target = isHovered ? HOVER_SLOTS[slotIndex] : REST_SLOTS[slotIndex];
          const isFront = slotIndex === 0;

          return (
            <motion.div
              key={cardId}
              initial={false}
              animate={{
                x: target.x,
                y: target.y,
                rotate: target.rotate,
                scale: target.scale,
                zIndex: target.zIndex,
              }}
              transition={DECK_SPRING}
              className={`${slotIndex === 0 ? "relative" : "absolute inset-0"} will-change-transform`}
              style={{ transformOrigin: "center bottom" }}
            >
              {/* Nested GPU-accelerated Ambient Levitation */}
              <motion.div
                animate={{ y: [0, -6, 0] }}
                transition={{
                  duration: 6,
                  repeat: Infinity,
                  ease: "easeInOut",
                  delay: idx * 0.9,
                }}
              >
                {renderCardContent(cardId, isFront)}
              </motion.div>
            </motion.div>
          );
        })}
      </motion.div>

      {/* Quiet Deck Position Indicator */}
      <div className="flex items-center justify-between px-1 pt-4">
        <div className="flex items-center gap-1.5 text-[11px] font-mono text-[#241B1D]/65">
          <Layers className="w-3.5 h-3.5 text-[#A44D68]" />
          <span>Hover to fan · Click to shuffle</span>
        </div>
        <div className="flex items-center gap-1.5">
          {(["blueprint", "extraction", "source"] as CardId[]).map((id) => {
            const active = order[0] === id;
            return (
              <span
                key={id}
                className={`h-1.5 rounded-full transition-all duration-300 ${
                  active ? "w-5 bg-[#A44D68]" : "w-1.5 bg-[#241B1D]/25"
                }`}
              />
            );
          })}
        </div>
      </div>
    </div>
  );
}

