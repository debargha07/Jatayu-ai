"use client";

import React, { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Search, ChevronLeft, ChevronRight, ArrowRight } from "lucide-react";

interface Step {
  step: number;
  title: string;
  subtitle: string;
  badge: string;
  viewContent: React.ReactNode;
}

export function ProductWalkthrough() {
  const [currentStep, setCurrentStep] = useState(0);

  const steps: Step[] = [
    {
      step: 1,
      badge: "STEP 1 • INTENT & DOMAIN",
      title: "Define your topic, scope, and resource limits.",
      subtitle:
        "Enter a research topic, year range, compute budget, and target registries. Agent 1 expands your topic into structured search queries.",
      viewContent: (
        <div className="space-y-4">
          <div className="p-4 rounded-[18px] bg-[#FAF4EA] border-2 border-ink space-y-2">
            <span className="text-[10px] font-mono uppercase tracking-wider text-ink-muted">
              Research Inquiry Input
            </span>
            <div className="rounded-xl bg-white border-2 border-ink p-3 flex items-center gap-3">
              <Search className="w-4 h-4 text-orchid-dark shrink-0" />
              <span className="text-xs sm:text-sm font-semibold text-ink">
                EEG driver fatigue detection using deep learning models
              </span>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 text-left text-xs">
            <div className="p-3 rounded-[14px] bg-white border border-ink">
              <span className="block text-[10px] font-mono text-ink-muted">Search Queries</span>
              <span className="font-bold text-ink">Expanded Sub-Queries</span>
            </div>
            <div className="p-3 rounded-[14px] bg-white border border-ink">
              <span className="block text-[10px] font-mono text-ink-muted">Publication Scope</span>
              <span className="font-bold text-ink">2019 – 2025</span>
            </div>
            <div className="p-3 rounded-[14px] bg-white border border-ink">
              <span className="block text-[10px] font-mono text-ink-muted">Registries</span>
              <span className="font-bold text-orchid-dark">OpenAlex, arXiv, Crossref</span>
            </div>
          </div>
        </div>
      ),
    },
    {
      step: 2,
      badge: "STEP 2 • DISCOVERY & RANKING",
      title: "Retrieve and deduplicate papers across registries.",
      subtitle:
        "Agent 2 queries external APIs concurrently, then Agent 3 deduplicates by canonical DOI and title similarity before ranking relevance.",
      viewContent: (
        <div className="space-y-2.5">
          <div className="flex items-center justify-between text-xs font-mono text-ink-muted pb-1 border-b border-cream-border">
            <span>Sample Ranked Literature</span>
            <span className="text-orchid-dark font-bold">Canonical DOIs Verified</span>
          </div>

          {[
            {
              title: "A Deep Residual Temporal Framework for Early Driver Drowsiness",
              venue: "IEEE Transactions on Intelligent Vehicles (2024)",
              cite: 112,
            },
            {
              title: "Cross-Subject Transfer Learning on Scalp Potentials with Graph Embeddings",
              venue: "Nature Scientific Reports (2023)",
              cite: 89,
            },
            {
              title: "Spatial-Spectral Decomposition of 32-Channel EEG for Continuous Vigilance",
              venue: "Neurocomputing (2024)",
              cite: 46,
            },
          ].map((paper, i) => (
            <div key={i} className="p-3 rounded-[14px] bg-white border-2 border-ink flex items-center justify-between shadow-sm">
              <div className="space-y-0.5 max-w-[80%]">
                <h6 className="font-heading font-bold text-xs text-ink truncate">{paper.title}</h6>
                <span className="text-[10px] font-serif italic text-ink-muted">{paper.venue}</span>
              </div>
              <div className="text-right shrink-0">
                <span className="px-2 py-0.5 rounded-full bg-orchid/30 border border-orchid text-[9px] font-mono font-bold text-ink">
                  {paper.cite} cites
                </span>
              </div>
            </div>
          ))}
        </div>
      ),
    },
    {
      step: 3,
      badge: "STEP 3 • ONTOLOGY & LINEAGE",
      title: "Inspect linked papers, datasets, and gap clusters.",
      subtitle:
        "View relationships between project themes, shared benchmark datasets, methodologies, and substantiated research gaps in React Flow.",
      viewContent: (
        <div className="space-y-2.5">
          <div className="flex items-center justify-between text-xs font-mono text-ink-muted pb-1 border-b border-cream-border">
            <span>Ontological Map &amp; Lineage</span>
            <span className="text-orchid-dark font-bold">Interactive Graph View</span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-xs">
            <div className="p-3 rounded-[14px] bg-white border-2 border-ink space-y-1 shadow-sm">
              <span className="text-[9px] font-mono uppercase text-orchid-dark font-bold">Root Subject</span>
              <p className="font-heading font-bold text-xs text-ink">In-Cabin Driver Vigilance</p>
              <p className="text-[10px] text-ink-muted">Linked peer-reviewed corpus</p>
            </div>
            <div className="p-3 rounded-[14px] bg-white border-2 border-ink space-y-1 shadow-sm">
              <span className="text-[9px] font-mono uppercase text-orchid-dark font-bold">Methodology Cluster</span>
              <p className="font-heading font-bold text-xs text-ink">Spatial-Temporal Attention</p>
              <p className="text-[10px] text-ink-muted">Wavelets &amp; State-Space Models</p>
            </div>
          </div>

          <div className="p-3 rounded-[14px] bg-white border border-ink flex items-center justify-between text-xs">
            <span className="text-ink font-semibold">Shared Benchmark Datasets:</span>
            <span className="font-mono text-[10px] font-bold text-orchid-dark bg-orchid/20 px-2.5 py-0.5 rounded-full border border-orchid">
              SEED • DEAP • SEED-VIG
            </span>
          </div>
        </div>
      ),
    },
    {
      step: 4,
      badge: "STEP 4 • FULL-TEXT EXTRACTION",
      title: "Parse PDFs across 17 scientific dimensions.",
      subtitle:
        "PyMuPDF extracts text chunks from open-access PDFs so Agent 5 can catalog models, datasets, hardware specs, metrics, and limitations.",
      viewContent: (
        <div className="grid grid-cols-2 gap-2.5 text-xs">
          <div className="p-3 rounded-[14px] bg-white border-2 border-ink space-y-1">
            <span className="text-[9px] font-mono uppercase text-orchid-dark font-bold">Extracted Method</span>
            <p className="font-bold text-xs text-ink">Spatial Transformer GNN</p>
            <p className="text-[10px] text-ink-muted">32-electrode scalp graph topology</p>
          </div>
          <div className="p-3 rounded-[14px] bg-white border-2 border-ink space-y-1">
            <span className="text-[9px] font-mono uppercase text-orchid-dark font-bold">Datasets &amp; Hardware</span>
            <p className="font-bold text-xs text-ink">SEED-VIG &amp; Single GPU</p>
            <p className="text-[10px] text-ink-muted">Reported batch inference latency</p>
          </div>
          <div className="col-span-2 p-3 rounded-[14px] bg-[#FAF4EA] border-2 border-ink space-y-1">
            <span className="text-[9px] font-mono uppercase text-ink-muted font-bold">Extracted Limitation Evidence</span>
            <p className="text-[11px] font-serif italic text-ink">
              &ldquo;Cross-subject accuracy drops noticeably when test participants have differing electrode contact impedance.&rdquo;
            </p>
          </div>
        </div>
      ),
    },
    {
      step: 5,
      badge: "STEP 5 • GAP DETECTION",
      title: "Categorize gaps across 12 academic classes.",
      subtitle:
        "Agent 7 aggregates paper limitations across the corpus to surface missing evaluations, scaling bottlenecks, and edge-case omissions.",
      viewContent: (
        <div className="space-y-2">
          <div className="p-4 rounded-[16px] bg-white border-2 border-ink space-y-1.5 shadow-sm">
            <div className="flex items-center justify-between">
              <span className="px-2.5 py-0.5 rounded-full bg-orchid text-[9px] font-mono font-bold text-ink border border-ink">
                Gap Class D • Generalization
              </span>
              <span className="text-[10px] font-mono text-ink-muted">Cross-paper evidence</span>
            </div>
            <h6 className="font-heading font-bold text-xs text-ink">
              Dry-Electrode Impedance Drift in Moving Vehicles
            </h6>
            <p className="text-[11px] text-ink-muted leading-snug">
              Most laboratory studies evaluate gel electrodes in static simulators rather than dry sensors under road vibration.
            </p>
          </div>
        </div>
      ),
    },
    {
      step: 6,
      badge: "STEP 6 • OPPORTUNITY & BLUEPRINT",
      title: "Generate feasibility-scored proposals and reports.",
      subtitle:
        "Agents 8–10 synthesize tiered proposals, check prior art, and compile a downloadable PDF/DOCX/BibTeX research blueprint.",
      viewContent: (
        <div className="p-4 rounded-[18px] bg-white border-2 border-ink space-y-2.5 shadow-elevated">
          <div className="flex items-center justify-between">
            <span className="px-2.5 py-0.5 rounded-full bg-orchid border border-ink text-[10px] font-mono font-bold text-ink">
              Generated Blueprint
            </span>
            <span className="text-[10px] font-mono text-ink-muted">Feasibility Scored</span>
          </div>
          <h5 className="font-heading font-bold text-xs sm:text-sm text-ink leading-snug">
            Contact-Loss Resilient State-Space Model for In-Cabin EEG Vigilance
          </h5>
          <p className="text-[11px] text-ink-muted">
            Includes falsifiable hypothesis, baseline benchmarks, compute requirements, and citation list.
          </p>
          <div className="pt-2 flex items-center justify-between border-t border-cream-border text-[10px] font-mono">
            <span className="text-orchid-dark font-bold">Novelty Checked vs. Corpus</span>
            <span className="px-2.5 py-1 rounded-full bg-ink text-cream font-bold">Export PDF / DOCX / BIB</span>
          </div>
        </div>
      ),
    },
  ];

  const current = steps[currentStep];

  return (
    <section className="py-20 bg-[#FAF4EA] border-y-2 border-ink">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 space-y-10">
        {/* Left-Aligned Header (no pill above headline) */}
        <div className="max-w-2xl space-y-2 text-left">
          <h2 className="font-heading font-extrabold text-3xl sm:text-5xl text-ink tracking-tight">
            How a research run works.
          </h2>
          <p className="text-base text-ink-muted leading-relaxed">
            Step through the six stages from initial research query to exportable blueprint.
          </p>
        </div>

        {/* Left-Aligned Step Indicator Tabs */}
        <div className="flex items-center justify-start gap-2 flex-wrap">
          {steps.map((s, idx) => (
            <button
              key={s.step}
              onClick={() => setCurrentStep(idx)}
              className={`px-4 py-1.5 rounded-full font-mono text-[11px] font-bold transition-all border-2 ${
                currentStep === idx
                  ? "bg-orchid text-ink border-ink shadow-sm scale-105"
                  : "bg-white text-ink border-cream-border hover:border-ink hover:bg-cream-surface"
              }`}
            >
              Step {s.step}
            </button>
          ))}
        </div>

        {/* Walkthrough Card Container */}
        <div className="card-editorial bg-white rounded-[24px] border-2 border-ink shadow-float overflow-hidden max-w-5xl">
          <div className="flex items-center justify-between px-5 py-3 border-b border-cream-border bg-cream-surface/70">
            <div className="flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-full bg-orchid border border-ink" />
              <span className="w-2.5 h-2.5 rounded-full bg-cream-subtle border border-ink" />
              <span className="w-2.5 h-2.5 rounded-full bg-ink/20 border border-ink" />
              <span className="ml-2 font-mono text-[10px] font-bold text-ink-muted">
                PIPELINE STAGE • {current.badge}
              </span>
            </div>

            <div className="flex items-center gap-1.5">
              <button
                onClick={() => setCurrentStep((prev) => (prev > 0 ? prev - 1 : steps.length - 1))}
                className="w-7 h-7 rounded-full border border-ink flex items-center justify-center hover:bg-orchid text-ink transition-colors"
                title="Previous step"
              >
                <ChevronLeft className="w-3.5 h-3.5" />
              </button>
              <button
                onClick={() => setCurrentStep((prev) => (prev < steps.length - 1 ? prev + 1 : 0))}
                className="w-7 h-7 rounded-full border border-ink flex items-center justify-center hover:bg-orchid text-ink transition-colors"
                title="Next step"
              >
                <ChevronRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>

          <div className="p-6 sm:p-8 space-y-6">
            <AnimatePresence mode="wait">
              <motion.div
                key={current.step}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -8 }}
                transition={{ duration: 0.22 }}
                className="space-y-6"
              >
                <div className="space-y-1.5">
                  <span className="text-[10px] font-mono tracking-widest uppercase font-bold text-orchid-dark bg-orchid/20 px-2.5 py-0.5 rounded-full border border-orchid/40 inline-block">
                    {current.badge}
                  </span>
                  <h3 className="font-heading font-extrabold text-xl sm:text-2xl text-ink">
                    {current.title}
                  </h3>
                  <p className="text-xs sm:text-sm text-ink-muted leading-relaxed max-w-2xl">
                    {current.subtitle}
                  </p>
                </div>

                <div className="min-h-[210px] flex flex-col justify-center">
                  {current.viewContent}
                </div>
              </motion.div>
            </AnimatePresence>

            <div className="flex items-center justify-between pt-4 border-t border-cream-border">
              <span className="text-[11px] font-mono text-ink-muted">
                Step <span className="font-bold text-ink">{current.step}</span> of {steps.length}
              </span>

              <button
                onClick={() => setCurrentStep((prev) => (prev < steps.length - 1 ? prev + 1 : 0))}
                className="btn-orchid px-5 py-2 text-xs font-bold flex items-center gap-1.5 border-2 border-ink shadow-sm hover:scale-105 transition-transform"
              >
                <span>{currentStep === steps.length - 1 ? "Restart Tour" : "Next Step"}</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
