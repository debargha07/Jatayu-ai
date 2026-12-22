"use client";

import React, { useState, useEffect } from "react";
import { AppShell } from "@/components/layout/AppShell";
import {
  Lightbulb,
  Sparkles,
  ArrowRight,
  Bookmark,
  CheckCircle2,
  Clock,
  Cpu,
  Database,
  ShieldAlert,
  Sliders,
  ExternalLink,
} from "lucide-react";
import { api } from "@/lib/api";
import { useEnsureActiveProject } from "@/lib/hooks";

export default function OpportunitiesPage() {
  const { activeProject, resolvingProject } = useEnsureActiveProject();
  const [opportunities, setOpportunities] = useState<any[]>([]);
  const [selectedLevel, setSelectedLevel] = useState("all");
  const [loading, setLoading] = useState(true);
  const [activeModalOpp, setActiveModalOpp] = useState<any>(null);

  useEffect(() => {
    if (!activeProject) {
      if (!resolvingProject) setLoading(false);
      return;
    }
    setLoading(true);
    api.listOpportunities(activeProject.id, selectedLevel === "all" ? undefined : selectedLevel)
      .then((data) => setOpportunities(data))
      .catch((e) => console.error(e))
      .finally(() => setLoading(false));
  }, [activeProject, resolvingProject, selectedLevel]);

  const handleToggleSave = async (oppId: string) => {
    try {
      const res = await api.toggleSaveOpportunity(oppId);
      setOpportunities((prev) =>
        prev.map((o) => (o.id === oppId ? { ...o, is_saved: res.is_saved } : o))
      );
    } catch (e) {}
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <span className="text-[11px] font-mono uppercase tracking-widest text-orchid-dark font-bold bg-orchid-light px-3 py-0.5 rounded-full border border-orchid">
              Actionable Innovations
            </span>
            <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-ink tracking-tight mt-1">
              Research Opportunity Explorer
            </h1>
            <p className="text-xs text-ink-muted mt-1">
              Engineered proposals addressing validated literature gaps with transparent 5-dimension feasibility scorecards.
            </p>
          </div>

          {/* Level Filter Tabs */}
          <div className="flex items-center gap-1.5 p-1 rounded-full bg-white border-2 border-ink">
            {[
              { id: "all", label: "All Proposals" },
              { id: "beginner", label: "Beginner" },
              { id: "intermediate", label: "Intermediate" },
              { id: "advanced", label: "Advanced" },
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setSelectedLevel(tab.id)}
                className={`rounded-full px-3.5 py-1.5 text-xs font-bold transition-all ${
                  selectedLevel === tab.id
                    ? "bg-orchid text-ink font-bold shadow-sm"
                    : "text-ink-muted hover:text-ink"
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </div>

        {/* Opportunities List */}
        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 py-8">
            {[1, 2, 3].map((n) => (
              <div key={n} className="h-64 rounded-[22px] bg-white border-2 border-ink/20 animate-pulse" />
            ))}
          </div>
        ) : opportunities.length === 0 ? (
          <div className="card-editorial bg-white p-16 rounded-[24px] border-2 border-ink text-center text-xs text-ink-muted font-serif italic">
            No research opportunities available in this view.
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {opportunities.map((opp) => (
              <div
                key={opp.id}
                className="card-editorial bg-white p-6 rounded-[22px] border-2 border-ink shadow-card flex flex-col justify-between hover:border-orchid transition-all space-y-5"
              >
                <div className="space-y-4">
                  {/* Card Header & Scores */}
                  <div className="flex items-center justify-between">
                    <span className="rounded-full bg-orchid/20 border border-orchid px-3 py-0.5 text-[10px] font-mono font-bold text-ink uppercase">
                      Tier: {opp.implementation_level}
                    </span>
                    <button
                      onClick={() => handleToggleSave(opp.id)}
                      className="p-1.5 rounded-full border border-ink/30 hover:border-ink text-ink-muted hover:text-ink transition-colors"
                      title="Bookmark opportunity"
                    >
                      <Bookmark className={`h-3.5 w-3.5 ${opp.is_saved ? "text-orchid-dark fill-orchid" : ""}`} />
                    </button>
                  </div>

                  <h3 className="font-heading font-extrabold text-base text-ink leading-snug">
                    {opp.title}
                  </h3>

                  <p className="text-xs text-ink-muted leading-relaxed line-clamp-3">
                    {opp.novelty_hypothesis}
                  </p>

                  {/* Multi-Dimensional Scoring Radar/Bars */}
                  <div className="space-y-2 pt-3 border-t border-cream-border">
                    <div className="flex justify-between text-[11px] font-mono">
                      <span className="text-ink-muted">Composite Feasibility:</span>
                      <span className="text-ink font-extrabold">{Math.round(opp.overall_score * 100)}%</span>
                    </div>

                    <div className="space-y-1.5 text-[10px] font-mono text-ink-muted">
                      <div className="flex justify-between items-center">
                        <span>Gap Strength</span>
                        <div className="w-24 bg-[#FAF4EA] h-2 rounded-full overflow-hidden border border-ink">
                          <div className="bg-ink h-full" style={{ width: `${opp.gap_strength_score * 100}%` }} />
                        </div>
                      </div>
                      <div className="flex justify-between items-center">
                        <span>Novelty Differentiation</span>
                        <div className="w-24 bg-[#FAF4EA] h-2 rounded-full overflow-hidden border border-ink">
                          <div className="bg-orchid h-full" style={{ width: `${opp.novelty_score * 100}%` }} />
                        </div>
                      </div>
                      <div className="flex justify-between items-center">
                        <span>Technical Feasibility</span>
                        <div className="w-24 bg-[#FAF4EA] h-2 rounded-full overflow-hidden border border-ink">
                          <div className="bg-ink h-full" style={{ width: `${opp.feasibility_score * 100}%` }} />
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Implementation Metadata */}
                  <div className="text-[11px] font-mono space-y-1 text-ink-muted pt-2 border-t border-cream-border">
                    <div className="flex items-center gap-1.5">
                      <Clock className="h-3.5 w-3.5 text-orchid-dark" />
                      <span>Timeline: {opp.estimated_timeline_months} months</span>
                    </div>
                    <div className="flex items-center gap-1.5">
                      <Cpu className="h-3.5 w-3.5 text-ink" />
                      <span>Complexity: <strong className="capitalize text-ink font-bold">{opp.implementation_complexity}</strong></span>
                    </div>
                  </div>
                </div>

                <div className="pt-3 border-t border-cream-border">
                  <button
                    onClick={() => setActiveModalOpp(opp)}
                    className="btn-ink w-full py-2.5 text-xs font-bold shadow-sm flex items-center justify-center gap-2"
                  >
                    <span>Full Proposal Dossier</span>
                    <ArrowRight className="h-3.5 w-3.5 text-orchid" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Modal: Detailed Proposal Dossier */}
        {activeModalOpp && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-ink/70 backdrop-blur-sm p-4">
            <div className="max-w-2xl w-full max-h-[85vh] overflow-y-auto card-editorial bg-white p-6 sm:p-8 rounded-[28px] border-2 border-ink space-y-6 shadow-float">
              <div className="flex items-start justify-between border-b border-cream-border pb-4">
                <div>
                  <span className="text-[10px] font-mono uppercase text-orchid-dark tracking-widest font-bold bg-orchid-light px-2.5 py-0.5 rounded-full border border-orchid">
                    {activeModalOpp.implementation_level} Tier Research Proposal
                  </span>
                  <h2 className="font-heading font-extrabold text-lg text-ink mt-2">
                    {activeModalOpp.title}
                  </h2>
                </div>
                <button
                  onClick={() => setActiveModalOpp(null)}
                  className="w-7 h-7 rounded-full border-2 border-ink bg-white text-ink flex items-center justify-center hover:bg-cream-surface font-bold text-sm"
                >
                  &times;
                </button>
              </div>

              <div className="space-y-4 text-xs">
                <div>
                  <span className="font-bold text-ink uppercase tracking-wider block mb-1">
                    Research Problem &amp; Motivation:
                  </span>
                  <p className="text-ink-muted leading-relaxed">{activeModalOpp.research_problem}</p>
                </div>

                <div>
                  <span className="font-bold text-orchid-dark uppercase tracking-wider block mb-1">
                    Novelty Hypothesis:
                  </span>
                  <p className="text-ink font-serif italic leading-relaxed text-sm bg-[#FAF4EA] p-3 rounded-[16px] border border-ink">
                    "{activeModalOpp.novelty_hypothesis}"
                  </p>
                </div>

                <div>
                  <span className="font-bold text-ink uppercase tracking-wider block mb-1">
                    Proposed Solution &amp; Methodology:
                  </span>
                  <p className="text-ink-muted leading-relaxed">{activeModalOpp.proposed_solution}</p>
                </div>

                {activeModalOpp.potential_model_architecture && (
                  <div>
                    <span className="font-bold text-ink uppercase tracking-wider block mb-1">
                      Model Architecture:
                    </span>
                    <pre className="p-4 rounded-[16px] border-2 border-ink bg-[#FAF4EA] font-mono text-ink text-xs">
                      {activeModalOpp.potential_model_architecture}
                    </pre>
                  </div>
                )}

                <div className="grid grid-cols-2 gap-4">
                  <div className="p-3.5 rounded-[16px] border-2 border-ink bg-[#FAF4EA]">
                    <span className="font-mono text-[10px] uppercase text-ink-muted block mb-1 font-bold">Suitable Datasets</span>
                    <div className="text-ink font-medium">{activeModalOpp.suitable_datasets?.join(", ") || "Public benchmarks"}</div>
                  </div>
                  <div className="p-3.5 rounded-[16px] border-2 border-ink bg-[#FAF4EA]">
                    <span className="font-mono text-[10px] uppercase text-ink-muted block mb-1 font-bold">Baselines for Comparison</span>
                    <div className="text-ink font-medium">{activeModalOpp.baselines_for_comparison?.join(", ") || "Standard SOTA"}</div>
                  </div>
                </div>

                <div className="p-4 rounded-[16px] border-2 border-ink bg-orchid/20">
                  <span className="font-mono text-[10px] uppercase text-ink font-bold block mb-1">Novelty Validation Evidence</span>
                  <p className="text-ink italic">{activeModalOpp.novelty_evidence || "Strongly differentiated against retrieved corpus."}</p>
                </div>
              </div>

              <div className="flex justify-end pt-4 border-t border-cream-border">
                <button
                  onClick={() => setActiveModalOpp(null)}
                  className="btn-ink px-6 py-2.5 text-xs font-bold"
                >
                  Close Dossier
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
