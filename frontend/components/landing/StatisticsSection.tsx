"use client";

import React from "react";
import { motion } from "framer-motion";

export function StatisticsSection() {
  const stats = [
    {
      value: "5",
      label: "Academic Search APIs",
      detail: "OpenAlex, arXiv, Crossref, PubMed, and Semantic Scholar (plus TinyFish when configured).",
    },
    {
      value: "17",
      label: "Extraction Dimensions",
      detail: "Structured fields parsed per paper covering methods, datasets, hardware, metrics, and limits.",
    },
    {
      value: "12",
      label: "Research Gap Classes",
      detail: "Categorization spanning generalization, scalability, dataset coverage, and evaluation gaps.",
    },
    {
      value: "10",
      label: "Specialized Agents",
      detail: "Sequential planning, discovery, ranking, PDF parsing, analysis, synthesis, and validation.",
    },
  ];

  return (
    <section className="py-20 sm:py-24 max-w-7xl mx-auto px-4 sm:px-6 space-y-10">
      <div className="max-w-2xl space-y-2 text-left">
        <h2 className="font-heading font-extrabold text-3xl sm:text-4xl text-ink tracking-tight">
          Built around transparent academic evidence.
        </h2>
        <p className="text-sm sm:text-base text-ink-muted leading-relaxed">
          Every search result and blueprint item traces back to external API records and extracted document text.
        </p>
      </div>

      {/* System Architecture Metrics Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        {stats.map((s, idx) => (
          <motion.div
            key={idx}
            initial={{ opacity: 0, y: 14 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.4, delay: idx * 0.06 }}
            className="card-academic bg-white p-6 rounded-[22px] border-2 border-ink shadow-card space-y-2 relative overflow-hidden group text-left"
          >
            <div className="absolute top-0 left-0 right-0 h-1.5 bg-orchid transition-all group-hover:h-2" />
            <div className="flex items-baseline justify-between">
              <span className="font-heading font-extrabold text-3xl sm:text-4xl text-ink tracking-tight">
                {s.value}
              </span>
              <span className="w-2 h-2 rounded-full bg-orchid" />
            </div>
            <h4 className="font-heading font-bold text-sm text-ink">{s.label}</h4>
            <p className="text-xs text-ink-muted leading-relaxed">{s.detail}</p>
          </motion.div>
        ))}
      </div>
    </section>
  );
}
