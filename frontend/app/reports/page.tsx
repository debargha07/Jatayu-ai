"use client";

import React, { useState, useEffect } from "react";
import { AppShell } from "@/components/layout/AppShell";
import {
  Files,
  Download,
  FileText,
  Clock,
  Eye,
  CheckCircle2,
  ExternalLink,
} from "lucide-react";
import { api } from "@/lib/api";
import { useEnsureActiveProject } from "@/lib/hooks";

export default function ReportsPage() {
  const { activeProject, resolvingProject } = useEnsureActiveProject();
  const [reports, setReports] = useState<any[]>([]);
  const [selectedReport, setSelectedReport] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!activeProject) {
      if (!resolvingProject) setLoading(false);
      return;
    }
    setLoading(true);
    api.listReports(activeProject.id)
      .then((data) => {
        setReports(data);
        if (data.length > 0) setSelectedReport(data[0]);
      })
      .catch((e) => console.error(e))
      .finally(() => setLoading(false));
  }, [activeProject, resolvingProject]);

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <span className="text-[11px] font-mono uppercase tracking-widest text-orchid-dark font-bold bg-orchid-light px-3 py-0.5 rounded-full border border-orchid">
              Publication &amp; Archive
            </span>
            <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-ink tracking-tight mt-1">
              Research Dossiers &amp; Reports
            </h1>
            <p className="text-xs text-ink-muted mt-1">
              Complete intelligence dossiers synthesized by Agent 10, ready for PDF, Word (.docx), and LaTeX export.
            </p>
          </div>

          {activeProject && (
            <div className="flex items-center gap-2 flex-wrap">
              <a
                href={api.getExportUrl(activeProject.id, "pdf")}
                download
                className="btn-ink px-5 py-2 text-xs font-bold shadow-sm flex items-center gap-1.5"
              >
                <Download className="h-3.5 w-3.5 text-orchid" />
                <span>Download PDF Dossier</span>
              </a>
              <a
                href={api.getExportUrl(activeProject.id, "docx")}
                download
                className="btn-outline-ink px-4 py-2 text-xs font-mono font-bold flex items-center gap-1.5"
              >
                <span>Word (.docx)</span>
              </a>
              <a
                href={api.getExportUrl(activeProject.id, "bibtex")}
                download
                className="btn-outline-ink px-4 py-2 text-xs font-mono font-bold flex items-center gap-1.5"
              >
                <span>BibTeX</span>
              </a>
            </div>
          )}
        </div>

        {/* Reports Content */}
        {loading ? (
          <div className="card-editorial bg-white p-12 rounded-[24px] border-2 border-ink text-center text-xs text-ink-muted font-mono animate-pulse">
            Loading generated dossiers...
          </div>
        ) : reports.length === 0 ? (
          <div className="card-editorial bg-white p-16 rounded-[24px] border-2 border-ink text-center text-xs text-ink-muted font-serif italic">
            No research reports synthesized yet. Launch an autonomous investigation to generate publication-grade dossiers.
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Left: Dossiers List (4 cols) */}
            <div className="lg:col-span-4 space-y-3">
              <div className="text-xs font-mono font-bold uppercase tracking-wider text-ink-muted px-1">
                Synthesized Dossiers ({reports.length})
              </div>
              {reports.map((rep) => (
                <div
                  key={rep.id}
                  onClick={() => setSelectedReport(rep)}
                  className={`card-editorial p-4 rounded-[18px] border-2 cursor-pointer transition-all space-y-2 ${selectedReport?.id === rep.id
                    ? "border-ink bg-orchid/20 shadow-card"
                    : "border-cream-border bg-white hover:border-ink"
                    }`}
                >
                  <div className="flex items-center justify-between text-[10px] font-mono text-ink-muted">
                    <span className="font-bold text-ink">v{rep.version || 1}.0</span>
                    <span>{new Date(rep.created_at).toLocaleDateString()}</span>
                  </div>
                  <h4 className="font-heading font-bold text-xs sm:text-sm text-ink leading-snug">
                    {rep.title}
                  </h4>
                  <div className="flex items-center gap-2 pt-1 text-[11px] font-mono text-orchid-dark font-bold">
                    <Eye className="w-3.5 h-3.5" />
                    <span>View Dossier Preview</span>
                  </div>
                </div>
              ))}
            </div>

            {/* Right: Markdown Dossier Preview (8 cols) */}
            <div className="lg:col-span-8 card-editorial bg-white p-6 sm:p-8 rounded-[24px] border-2 border-ink shadow-card space-y-4">
              {selectedReport ? (
                <>
                  <div className="flex items-center justify-between pb-3 border-b border-cream-border">
                    <h3 className="font-heading font-extrabold text-base text-ink">
                      {selectedReport.title}
                    </h3>
                    <div className="flex items-center gap-2 text-xs font-mono text-ink-muted">
                      <span>Generated by Agent 10</span>
                      <span>&bull;</span>
                      <span className="text-orchid-dark font-bold">Verified Truth</span>
                    </div>
                  </div>

                  <div className="rounded-[18px] bg-[#FAF4EA] p-6 border-2 border-ink text-xs leading-relaxed max-h-[600px] overflow-y-auto space-y-4 font-serif text-ink">
                    <div className="font-mono text-[11px] text-ink-muted border-b border-cream-border pb-2">
                      EXECUTIVE RESEARCH DOSSIER • REPORTLAB &amp; PYTHON-DOCX CERTIFIED
                    </div>
                    <div className="whitespace-pre-wrap leading-relaxed text-sm">
                      {selectedReport.content_markdown}
                    </div>
                  </div>
                </>
              ) : (
                <div className="text-center py-20 text-xs text-ink-muted font-serif italic">
                  Select a report from the list to preview.
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
