"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { Download, Layers, GitBranch, Plus } from "lucide-react";
import { api } from "@/lib/api";
import { useEnsureActiveProject } from "@/lib/hooks";

export default function LiteratureReviewPage() {
  const { activeProject, resolvingProject } = useEnsureActiveProject();
  const [papers, setPapers] = useState<any[]>([]);
  const [gaps, setGaps] = useState<any[]>([]);
  const [citationStyle, setCitationStyle] = useState<"IEEE" | "APA" | "BibTeX">("IEEE");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!activeProject) {
      if (!resolvingProject) setLoading(false);
      return;
    }
    setLoading(true);
    Promise.all([
      api.listProjectPapers(activeProject.id).catch(() => []),
      api.getProjectGaps(activeProject.id).catch(() => []),
    ])
      .then(([paperList, gapList]) => {
        setPapers(paperList);
        setGaps(gapList);
      })
      .finally(() => setLoading(false));
  }, [activeProject, resolvingProject]);

  // Group methodologies & sources from real retrieved papers
  const sourceCounts = papers.reduce<Record<string, number>>((acc, p) => {
    const src = p.primary_source || "Other";
    acc[src] = (acc[src] || 0) + 1;
    return acc;
  }, {});

  const methodologies = Array.from(
    new Set(
      papers
        .map((p) => p.analysis?.proposed_model || p.analysis?.research_methodology)
        .filter(Boolean)
    )
  ).slice(0, 6);

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <span className="text-[11px] font-mono uppercase tracking-widest text-orchid-dark font-bold bg-orchid-light px-3 py-0.5 rounded-full border border-orchid">
              Synthesis Engine
            </span>
            <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-ink tracking-tight mt-1">
              Structured Literature Review
            </h1>
            <p className="text-xs text-ink-muted mt-1">
              {activeProject
                ? `Thematic synthesis and traceable bibliography for "${activeProject.title}".`
                : "Select or create a research project to inspect its synthesized literature review."}
            </p>
          </div>

          <div className="flex items-center gap-2">
            {activeProject && papers.length > 0 && (
              <a
                href={api.getExportUrl(activeProject.id, "bibtex")}
                download
                className="btn-ink px-5 py-2 text-xs font-bold flex items-center gap-1.5 shadow-sm"
              >
                <Download className="h-3.5 w-3.5 text-orchid" />
                <span>Export BibTeX</span>
              </a>
            )}
          </div>
        </div>

        {loading ? (
          <div className="space-y-4 py-4">
            {[1, 2, 3].map((n) => (
              <div key={n} className="h-36 rounded-[24px] bg-white border-2 border-ink/20 animate-pulse" />
            ))}
          </div>
        ) : !activeProject || papers.length === 0 ? (
          <div className="card-editorial bg-white p-12 rounded-[24px] border-2 border-ink text-center space-y-4">
            <h3 className="font-heading font-bold text-base text-ink">
              No literature synthesized yet
            </h3>
            <p className="text-xs text-ink-muted max-w-md mx-auto">
              Start an autonomous research project so Agents 1–6 can collect, parse, and synthesize peer-reviewed papers for your topic.
            </p>
            <Link
              href="/research/new"
              className="btn-ink px-6 py-2.5 text-xs font-bold inline-flex items-center gap-1.5"
            >
              <Plus className="h-3.5 w-3.5" />
              <span>Start Research Project</span>
            </Link>
          </div>
        ) : (
          <div className="space-y-6">
            {/* Section 1: Corpus Overview & Methodologies */}
            <div className="card-editorial bg-white p-6 sm:p-8 rounded-[24px] border-2 border-ink shadow-card space-y-4">
              <div className="flex items-center gap-2 pb-2 border-b border-cream-border">
                <Layers className="h-4 w-4 text-orchid-dark" />
                <h2 className="font-heading text-sm font-extrabold text-ink uppercase tracking-wider">
                  1. Retrieved Corpus &amp; Methodologies
                </h2>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-1">
                <div className="rounded-[18px] border-2 border-ink bg-[#FAF4EA] p-5 space-y-1.5">
                  <span className="font-mono text-[10px] text-orchid-dark uppercase font-bold">Corpus Size</span>
                  <h4 className="font-heading text-lg font-extrabold text-ink">{papers.length} Verified Papers</h4>
                  <p className="text-[11px] text-ink-muted">
                    Open access full text available for {papers.filter((p) => p.is_open_access).length} papers.
                  </p>
                </div>

                <div className="rounded-[18px] border-2 border-ink bg-[#FAF4EA] p-5 space-y-1.5">
                  <span className="font-mono text-[10px] text-ink uppercase font-bold">Registry Provenance</span>
                  <h4 className="font-heading text-sm font-bold text-ink">
                    {Object.entries(sourceCounts)
                      .map(([src, cnt]) => `${src} (${cnt})`)
                      .join(" • ")}
                  </h4>
                  <p className="text-[11px] text-ink-muted">Retrieved directly from official academic APIs.</p>
                </div>

                <div className="rounded-[18px] border-2 border-ink bg-[#FAF4EA] p-5 space-y-1.5">
                  <span className="font-mono text-[10px] text-orchid-dark uppercase font-bold">Methods Extracted</span>
                  <h4 className="font-heading text-sm font-bold text-ink">
                    {methodologies.length > 0 ? methodologies.slice(0, 2).join(", ") : "Pending Deep Analysis"}
                  </h4>
                  <p className="text-[11px] text-ink-muted">
                    {methodologies.length} distinct architectural or empirical approaches identified.
                  </p>
                </div>
              </div>
            </div>

            {/* Section 2: Substantiated Gap & Limitation Synthesis */}
            <div className="card-editorial bg-white p-6 sm:p-8 rounded-[24px] border-2 border-ink shadow-card space-y-4">
              <div className="flex items-center gap-2 pb-2 border-b border-cream-border">
                <GitBranch className="h-4 w-4 text-orchid-dark" />
                <h2 className="font-heading text-sm font-extrabold text-ink uppercase tracking-wider">
                  2. Synthesized Gaps &amp; Literature Limitations ({gaps.length})
                </h2>
              </div>

              {gaps.length > 0 ? (
                <div className="space-y-3 text-xs leading-relaxed text-ink">
                  {gaps.map((g, idx) => (
                    <div key={g.id || idx} className="p-4 rounded-[16px] border-2 border-ink bg-[#FAF4EA] space-y-1.5">
                      <div className="flex items-center justify-between gap-2">
                        <strong className="text-ink font-bold">{g.title}</strong>
                        <span className="font-mono text-[10px] px-2.5 py-0.5 rounded-full bg-orchid/30 border border-orchid text-ink font-bold shrink-0">
                          {g.category}
                        </span>
                      </div>
                      <p className="text-ink-muted">{g.description}</p>
                      {g.evidence_from_limitations && (
                        <p className="text-[11px] font-mono text-ink/80 pt-1">
                          Evidence: {g.evidence_from_limitations}
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-ink-muted">
                  No gap synthesis records generated for this project yet.
                </p>
              )}
            </div>

            {/* Section 3: Traceable Bibliography */}
            <div className="card-editorial bg-white p-6 sm:p-8 rounded-[24px] border-2 border-ink shadow-card space-y-4">
              <div className="flex items-center justify-between pb-2 border-b border-cream-border">
                <h2 className="font-heading text-sm font-extrabold text-ink uppercase tracking-wider">
                  3. Traceable Literature Bibliography ({papers.length} Works)
                </h2>
                <div className="flex items-center gap-1.5 text-xs font-mono">
                  <span className="text-ink-muted">Citation Style:</span>
                  {(["IEEE", "APA", "BibTeX"] as const).map((style) => (
                    <button
                      key={style}
                      onClick={() => setCitationStyle(style)}
                      className={`px-3 py-1 rounded-full text-[10px] font-bold border transition-all ${citationStyle === style
                          ? "bg-ink text-cream border-ink"
                          : "bg-white text-ink border-cream-border hover:border-ink"
                        }`}
                    >
                      {style}
                    </button>
                  ))}
                </div>
              </div>

              <div className="space-y-3">
                {papers.map((p, idx) => (
                  <div key={p.id} className="p-4 rounded-[16px] border border-ink/30 bg-[#FAF4EA] space-y-1 text-xs">
                    <div className="font-mono text-[11px] text-orchid-dark font-bold">
                      [{idx + 1}] {citationStyle === "IEEE" ? "IEEE Standard Format" : citationStyle}
                    </div>
                    <div className="font-medium text-ink">
                      {p.authors?.map((a: any) => a.name).join(", ") || "Author Unknown"}. &ldquo;{p.title}.&rdquo;{" "}
                      <em>{p.venue || "Academic Publication"}</em>, {p.publication_year || "N/A"}.
                    </div>
                    {p.doi && (
                      <div className="text-[10px] font-mono text-ink-muted">
                        DOI: {p.doi}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
