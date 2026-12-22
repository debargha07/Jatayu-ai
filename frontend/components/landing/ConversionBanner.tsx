"use client";

import React from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowRight } from "lucide-react";

export function ConversionBanner() {
  return (
    <section className="relative max-w-7xl mx-auto px-4 sm:px-6 pb-20 pt-4">
      {/* Left-Aligned Split Orchid Pink Banner */}
      <motion.div
        initial={{ opacity: 0, y: 14 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true }}
        transition={{ duration: 0.45 }}
        className="relative z-10 rounded-[28px] bg-orchid border-2 border-ink p-8 sm:p-12 lg:p-14 shadow-float overflow-hidden flex flex-col lg:flex-row lg:items-center justify-between gap-8 text-left"
      >
        <div className="max-w-2xl space-y-3 relative z-10">
          <h2 className="font-heading font-extrabold text-3xl sm:text-4xl lg:text-5xl text-ink tracking-tight leading-[1.08]">
            Start a structured literature investigation.
          </h2>

          <p className="font-sans text-sm sm:text-base text-ink/85 max-w-xl leading-relaxed">
            Configure your topic, year bounds, and hardware constraints to run the 10-agent analysis pipeline or search open registries directly.
          </p>
        </div>

        <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 shrink-0 relative z-10">
          <Link
            href="/research/new"
            className="btn-ink px-7 py-3.5 text-sm font-bold flex items-center justify-center gap-2 shadow-elevated hover:scale-[1.02] transition-all"
          >
            <span>New research project</span>
            <ArrowRight className="w-4 h-4 text-orchid" />
          </Link>

          <Link
            href="/discover"
            className="btn-outline-ink px-6 py-3.5 text-sm font-bold bg-white/90 hover:bg-ink hover:text-cream transition-all border-2 border-ink text-center"
          >
            <span>Search papers</span>
          </Link>
        </div>
      </motion.div>
    </section>
  );
}
