"use client";

import React from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import {
  Search,
  GitBranch,
  BookOpen,
  AlertCircle,
  Lightbulb,
  FileCheck2,
  ArrowRight,
  Check,
} from "lucide-react";

interface FeatureStoryItem {
  id: string;
  badge: string;
  icon: any;
  headline: string;
  description: string;
  bullets: string[];
  metric: { value: string; label: string };
  actionLink: { label: string; href: string };
}

export function FeatureStory() {
  const features: FeatureStoryItem[] = [
    {
      id: "feature-01",
      badge: "CAPABILITY 01",
      icon: Search,
      headline: "Multi-source academic search with real DOIs.",
      description:
        "Run federated queries across OpenAlex, arXiv, Crossref, and PubMed. Keywords are expanded into sub-queries to retrieve relevant studies without fabricated citations.",
      bullets: [
        "Polite-pool API integration across major registries",
        "Relevance ranking using keyword overlap, recency, and citations",
        "Open-access PDF URL detection and local caching",
      ],
      metric: { value: "5 Sources", label: "Federated Search" },
      actionLink: { label: "Open literature search", href: "/discover" },
    },
    {
      id: "feature-02",
      badge: "CAPABILITY 02",
      icon: GitBranch,
      headline: "Map relationships across papers, gaps, and ideas.",
      description:
        "Inspect how collected papers, detected limitations, and proposed research directions connect in an interactive React Flow graph with category filters.",
      bullets: [
        "Project, paper, gap, and opportunity node types",
        "Filter views by entity category",
        "Inspect node metadata and provenance inline",
      ],
      metric: { value: "100%", label: "Source Traceability" },
      actionLink: { label: "View knowledge graph", href: "/knowledge-graph" },
    },
    {
      id: "feature-03",
      badge: "CAPABILITY 03",
      icon: BookOpen,
      headline: "Extract 17 structured fields from paper text.",
      description:
        "JATAYU parses downloaded open-access PDFs with PyMuPDF to extract methods, datasets, hardware constraints, evaluation metrics, and explicit limitations.",
      bullets: [
        "Distinguishes full-text extractions from abstract-only passes",
        "Links extracted facts to stored paper chunks",
        "Side-by-side matrix comparing all papers in a project",
      ],
      metric: { value: "17", label: "Extraction Fields" },
      actionLink: { label: "Configure pipeline", href: "/research/new" },
    },
    {
      id: "feature-04",
      badge: "CAPABILITY 04",
      icon: AlertCircle,
      headline: "Classify research gaps across 12 categories.",
      description:
        "Identify missing evaluations, sample constraints, hardware limits, and methodological contradictions directly from author-stated limitations.",
      bullets: [
        "12 academic gap classes from generalization to efficiency",
        "Verbatim limitation excerpts attached as evidence",
        "Impact and confidence ratings per gap",
      ],
      metric: { value: "12", label: "Gap Categories" },
      actionLink: { label: "Explore gap matrix", href: "/gap-analysis" },
    },
    {
      id: "feature-05",
      badge: "CAPABILITY 05",
      icon: Lightbulb,
      headline: "Score opportunities against real constraints.",
      description:
        "Turn substantiated gaps into concrete project proposals scored for novelty, technical feasibility, compute budget, and expected timeline.",
      bullets: [
        "Beginner, intermediate, and advanced implementation tiers",
        "Matched to single-GPU, CPU, or cluster environments",
        "Prior-art validation check against retrieved literature",
      ],
      metric: { value: "3 Tiers", label: "Proposal Levels" },
      actionLink: { label: "Browse opportunities", href: "/opportunities" },
    },
    {
      id: "feature-06",
      badge: "CAPABILITY 06",
      icon: FileCheck2,
      headline: "Export structured dossiers and bibliographies.",
      description:
        "Compile literature summaries, hypotheses, baseline experiments, and citation lists into downloadable reports and reference files.",
      bullets: [
        "Falsifiable hypotheses with validation metrics",
        "PDF generation via ReportLab",
        "Exports for Word (.docx), BibTeX (.bib), and Markdown",
      ],
      metric: { value: "4 Formats", label: "PDF • DOCX • BIB • MD" },
      actionLink: { label: "View reports", href: "/reports" },
    },
  ];

  return (
    <section id="features" className="py-20 sm:py-24 bg-cream border-t-2 border-ink relative overflow-hidden">
      <div className="absolute top-1/3 -right-20 w-[420px] h-[420px] rounded-full bg-orchid/15 blur-3xl pointer-events-none" />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 relative z-10">
        {/* Left-Aligned Section Header (no pill above headline) */}
        <div className="max-w-2xl space-y-3 mb-12 text-left">
          <h2 className="font-heading font-extrabold text-3xl sm:text-5xl text-ink tracking-tight">
            What the 10-agent pipeline handles.
          </h2>
          <p className="font-sans text-base sm:text-lg text-ink-muted leading-relaxed">
            Each stage persists intermediate outputs to your project workspace, keeping claims grounded in retrieved papers.
          </p>
        </div>

        {/* Clean 3-Column Editorial Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-7">
          {features.map((feat, index) => {
            const Icon = feat.icon;
            return (
              <motion.div
                key={feat.id}
                initial={{ opacity: 0, y: 18 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, margin: "-40px" }}
                transition={{ duration: 0.45, delay: index * 0.06 }}
                className="card-academic bg-white p-7 rounded-[24px] border-2 border-ink shadow-card flex flex-col justify-between transition-all group relative overflow-hidden"
              >
                <div className="absolute top-0 left-0 right-0 h-1.5 bg-orchid transition-all group-hover:h-2" />

                <div className="space-y-5 pt-1">
                  <div className="flex items-center justify-between pb-3 border-b border-cream-border">
                    <span className="text-[11px] font-mono font-bold tracking-wider text-orchid-dark uppercase bg-orchid/15 px-2.5 py-0.5 rounded-full border border-orchid/40">
                      {feat.badge}
                    </span>
                    <div className="text-right">
                      <span className="block font-heading font-extrabold text-lg text-ink leading-none">
                        {feat.metric.value}
                      </span>
                      <span className="text-[9px] font-mono text-ink-muted uppercase">
                        {feat.metric.label}
                      </span>
                    </div>
                  </div>

                  <div className="space-y-3">
                    <div className="w-11 h-11 rounded-2xl bg-orchid/20 border-2 border-ink flex items-center justify-center text-ink group-hover:bg-orchid group-hover:scale-105 transition-all shadow-xs">
                      <Icon className="w-5 h-5 text-ink" />
                    </div>
                    <h3 className="font-heading font-extrabold text-lg text-ink leading-snug">
                      {feat.headline}
                    </h3>
                  </div>

                  <p className="font-sans text-xs sm:text-sm text-ink-muted leading-relaxed">
                    {feat.description}
                  </p>

                  <ul className="space-y-2 pt-1">
                    {feat.bullets.map((b, idx) => (
                      <li key={idx} className="flex items-start gap-2 text-xs text-ink/90 font-medium">
                        <span className="w-4 h-4 rounded-full bg-orchid/30 border border-orchid flex items-center justify-center text-ink shrink-0 mt-0.5">
                          <Check className="w-2.5 h-2.5 text-ink font-extrabold" />
                        </span>
                        <span>{b}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="pt-5 mt-5 border-t border-cream-border">
                  <Link
                    href={feat.actionLink.href}
                    className="inline-flex items-center gap-1.5 text-xs font-heading font-bold text-ink hover:text-orchid-dark transition-colors group/link"
                  >
                    <span>{feat.actionLink.label}</span>
                    <ArrowRight className="w-3.5 h-3.5 text-orchid-dark transition-transform group-hover/link:translate-x-1" />
                  </Link>
                </div>
              </motion.div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
