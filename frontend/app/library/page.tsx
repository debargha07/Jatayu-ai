"use client";

import React, { useState, useEffect } from "react";
import { AppShell } from "@/components/layout/AppShell";
import {
  BookOpen,
  Bookmark,
  ExternalLink,
  Search,
  Filter,
  Grid,
  List,
  Layers,
  FileText,
} from "lucide-react";
import { api } from "@/lib/api";
import { useAppStore } from "@/lib/store";

export default function LibraryPage() {
  const { activeProject } = useAppStore();
  const [papers, setPapers] = useState<any[]>([]);
  const [viewMode, setViewMode] = useState<"card" | "table">("card");
  const [search, setSearch] = useState("");
  const [bookmarkOnly, setBookmarkOnly] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (activeProject) {
      setLoading(true);
      api.listProjectPapers(activeProject.id)
        .then((data) => setPapers(data))
        .catch(() => {})
        .finally(() => setLoading(false));
    } else {
      api.listProjects()
        .then(async (projects) => {
          if (projects.length > 0) {
            const data = await api.listProjectPapers(projects[0].id);
            setPapers(data);
          }
        })
        .finally(() => setLoading(false));
    }
  }, [activeProject]);

  const filteredPapers = papers.filter((p) => {
    if (bookmarkOnly && !p.is_bookmarked) return false;
    if (search) {
      const q = search.toLowerCase();
      return p.title.toLowerCase().includes(q) || (p.abstract && p.abstract.toLowerCase().includes(q));
    }
    return true;
  });

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <span className="text-[11px] font-mono uppercase tracking-widest text-orchid-dark font-bold bg-orchid-light px-3 py-0.5 rounded-full border border-orchid">
              Corpus Management
            </span>
            <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-ink tracking-tight mt-1">
              Research Paper Library
            </h1>
            <p className="text-xs text-ink-muted mt-1">
              Collected literature, extracted methodologies, and indexed full-text documents.
            </p>
          </div>

          <div className="flex items-center gap-1.5 p-1 rounded-full bg-white border-2 border-ink">
            <button
              onClick={() => setViewMode("card")}
              className={`p-1.5 rounded-full text-xs transition-all ${
                viewMode === "card" ? "bg-ink text-cream" : "text-ink hover:bg-cream-surface"
              }`}
              title="Card View"
            >
              <Grid className="h-4 w-4" />
            </button>
            <button
              onClick={() => setViewMode("table")}
              className={`p-1.5 rounded-full text-xs transition-all ${
                viewMode === "table" ? "bg-ink text-cream" : "text-ink hover:bg-cream-surface"
              }`}
              title="Table View"
            >
              <List className="h-4 w-4" />
            </button>
          </div>
        </div>

        {/* Filters Bar */}
        <div className="card-editorial bg-white p-4 rounded-[22px] border-2 border-ink shadow-sm flex flex-col sm:flex-row items-center justify-between gap-3">
          <div className="relative w-full sm:w-80">
            <Search className="absolute left-4 top-3 h-4 w-4 text-orchid-dark" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search collected papers..."
              className="w-full rounded-full border-2 border-ink bg-cream-surface pl-10 pr-4 py-2 text-xs font-medium text-ink focus:border-orchid focus:outline-none"
            />
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={() => setBookmarkOnly(!bookmarkOnly)}
              className={`rounded-full px-4 py-2 text-xs font-bold border-2 transition-all flex items-center gap-1.5 ${
                bookmarkOnly ? "border-ink bg-orchid text-ink" : "border-cream-border bg-[#FAF4EA] text-ink hover:border-ink"
              }`}
            >
              <Bookmark className="h-3.5 w-3.5" />
              <span>Bookmarked Only</span>
            </button>
            <span className="text-xs font-mono text-ink-muted font-bold">Total: {filteredPapers.length} papers</span>
          </div>
        </div>

        {/* Content View */}
        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 py-8">
            {[1, 2, 3, 4].map((n) => (
              <div key={n} className="h-36 rounded-[20px] bg-white border-2 border-ink/20 animate-pulse" />
            ))}
          </div>
        ) : filteredPapers.length === 0 ? (
          <div className="card-editorial bg-white p-16 rounded-[24px] border-2 border-ink text-center text-xs text-ink-muted font-serif italic">
            No papers in this view. Run an autonomous investigation or discover papers to add them to your library.
          </div>
        ) : viewMode === "card" ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {filteredPapers.map((p) => (
              <div
                key={p.id}
                className="card-editorial bg-white p-5 rounded-[20px] border-2 border-ink shadow-sm hover:border-orchid transition-all flex flex-col justify-between space-y-3"
              >
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="rounded-full bg-orchid/20 border border-orchid px-2.5 py-0.5 text-[10px] font-mono text-ink font-bold">
                      {p.primary_source}
                    </span>
                    <span className="text-[11px] font-mono text-ink-muted font-bold">{p.publication_year || "N/A"}</span>
                  </div>

                  <h3 className="font-heading text-sm font-extrabold text-ink leading-snug">
                    {p.title}
                  </h3>

                  <p className="text-xs text-ink-muted line-clamp-2 mt-1 leading-relaxed">
                    {p.abstract || "No abstract text in metadata."}
                  </p>
                </div>

                <div className="pt-3 border-t border-cream-border flex items-center justify-between text-[11px] font-mono text-ink-muted">
                  <span className="text-orchid-dark font-bold">Citations: {p.citation_count || 0}</span>
                  {p.pdf_url && (
                    <a
                      href={p.pdf_url}
                      target="_blank"
                      rel="noreferrer"
                      className="text-ink font-bold hover:text-orchid-dark flex items-center gap-1"
                    >
                      <span>Read PDF</span>
                      <ExternalLink className="h-3 w-3" />
                    </a>
                  )}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="card-editorial bg-white p-6 rounded-[24px] border-2 border-ink shadow-card overflow-x-auto">
            <table className="w-full text-left text-xs border-collapse font-sans">
              <thead>
                <tr className="border-b-2 border-ink text-[11px] font-mono text-ink uppercase font-bold">
                  <th className="py-2.5 pr-4">Title</th>
                  <th className="py-2.5 px-3">Year</th>
                  <th className="py-2.5 px-3">Source</th>
                  <th className="py-2.5 px-3">Citations</th>
                  <th className="py-2.5 pl-3 text-right">PDF</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-cream-border">
                {filteredPapers.map((p) => (
                  <tr key={p.id} className="hover:bg-cream-surface">
                    <td className="py-3 pr-4 font-bold text-ink max-w-md truncate">{p.title}</td>
                    <td className="py-3 px-3 font-mono text-ink-muted">{p.publication_year || "N/A"}</td>
                    <td className="py-3 px-3 text-ink-muted">{p.primary_source}</td>
                    <td className="py-3 px-3 font-bold text-orchid-dark">{p.citation_count || 0}</td>
                    <td className="py-3 pl-3 text-right">
                      {p.pdf_url ? (
                        <a href={p.pdf_url} target="_blank" rel="noreferrer" className="text-ink font-bold hover:underline">
                          PDF
                        </a>
                      ) : (
                        <span className="text-ink-muted">--</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </AppShell>
  );
}
