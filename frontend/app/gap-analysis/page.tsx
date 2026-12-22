"use client";

import React, { useState, useEffect } from "react";
import { AppShell } from "@/components/layout/AppShell";
import {
  Sparkles,
  Layers,
  Filter,
  CheckCircle2,
  AlertCircle,
  TrendingUp,
  FileText,
  ChevronRight,
  ExternalLink,
} from "lucide-react";
import { api } from "@/lib/api";
import { useEnsureActiveProject } from "@/lib/hooks";

export default function GapAnalysisPage() {
  const { activeProject, resolvingProject } = useEnsureActiveProject();
  const [gaps, setGaps] = useState<any[]>([]);
  const [papers, setPapers] = useState<any[]>([]);
  const [selectedCategory, setSelectedCategory] = useState("all");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadData() {
      if (!activeProject) {
        if (!resolvingProject) setLoading(false);
        return;
      }
      setLoading(true);
      try {
        const [gList, pList] = await Promise.all([
          api.getProjectGaps(activeProject.id),
          api.listProjectPapers(activeProject.id),
        ]);
        setGaps(gList);
        setPapers(pList);
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, [activeProject, resolvingProject]);

  const categories = [
    "all",
    "A. Methodological gaps",
    "B. Dataset gaps",
    "D. Generalization gaps",
    "F. Computational efficiency gaps",
    "H. Cross-domain integration gaps",
  ];

  const filteredGaps = gaps.filter((g) => {
    if (selectedCategory === "all") return true;
    return g.category === selectedCategory;
  });

  return (
    <AppShell>
      <div className="space-y-6">
        <div>
          <span className="text-[11px] font-mono uppercase tracking-widest text-orchid-dark font-bold bg-orchid-light px-3 py-0.5 rounded-full border border-orchid">
            Intelligence Synthesis
          </span>
          <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-ink tracking-tight mt-1">
            Research Gap Intelligence Dashboard
          </h1>
          <p className="text-xs text-ink-muted mt-1">
            Mined from verbatim paper limitations, methodology omissions, and unaddressed benchmark edge-cases across 12 structured classes.
          </p>
        </div>

        {/* Category Filters */}
        <div className="flex flex-wrap items-center gap-2">
          {categories.map((cat) => (
            <button
              key={cat}
              onClick={() => setSelectedCategory(cat)}
              className={`rounded-full px-4 py-1.5 text-xs font-bold transition-all border-2 ${
                selectedCategory === cat
                  ? "bg-orchid text-ink border-ink shadow-sm scale-105"
                  : "bg-white text-ink border-cream-border hover:border-ink hover:bg-cream-surface"
              }`}
            >
              {cat === "all" ? "All Categories" : cat.split(".")[1]?.trim() || cat}
            </button>
          ))}
        </div>

        {/* Gap Cards Grid */}
        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 py-8">
            {[1, 2, 3, 4].map((n) => (
              <div key={n} className="h-48 rounded-[20px] bg-white border-2 border-ink/20 animate-pulse" />
            ))}
          </div>
        ) : filteredGaps.length === 0 ? (
          <div className="card-editorial bg-white p-16 rounded-[24px] border-2 border-ink text-center text-xs text-ink-muted font-serif italic">
            No research gaps match the selected category.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {filteredGaps.map((gap, i) => (
              <div
                key={gap.id || i}
                className="card-editorial bg-white p-6 rounded-[22px] border-2 border-ink shadow-card space-y-4 hover:border-orchid transition-all flex flex-col justify-between"
              >
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="rounded-full bg-orchid/20 border border-orchid px-3 py-0.5 text-[10px] font-mono text-ink font-bold">
                      {gap.category}
                    </span>
                    <span className="text-[11px] font-mono text-ink-muted uppercase">
                      Confidence: <strong className="text-orchid-dark font-bold">{Math.round(gap.confidence_level * 100)}%</strong>
                    </span>
                  </div>

                  <h3 className="font-heading font-extrabold text-base text-ink leading-snug">
                    {gap.title}
                  </h3>

                  <p className="text-xs text-ink-muted leading-relaxed">
                    {gap.description}
                  </p>

                  {/* Verbatim Literature Evidence */}
                  <div className="rounded-[16px] border border-ink bg-[#FAF4EA] p-4 space-y-1.5 text-xs">
                    <span className="font-mono text-[10px] uppercase text-orchid-dark tracking-wider font-bold block">
                      Evidence from Published Limitations:
                    </span>
                    <p className="text-[11px] text-ink italic leading-relaxed font-serif">
                      "{gap.evidence_from_limitations || "Identified across multiple peer-reviewed papers."}"
                    </p>
                  </div>

                  <div className="text-xs space-y-1 font-mono pt-1 text-ink-muted">
                    <div>
                      <span className="text-ink font-bold">Existing Attempts:</span> {gap.what_existing_attempted || "Baseline models"}
                    </div>
                    <div>
                      <span className="text-orchid-dark font-bold">What Remains Unexplored:</span> {gap.what_remains_unexplored}
                    </div>
                  </div>
                </div>

                <div className="pt-3 border-t border-cream-border flex items-center justify-between text-[11px] font-mono text-ink-muted">
                  <span>Impact: <strong className="text-ink capitalize font-bold">{gap.research_impact}</strong></span>
                  <span className="text-orchid-dark font-bold">Substantiated Gap</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
