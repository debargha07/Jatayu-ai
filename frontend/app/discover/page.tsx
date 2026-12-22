"use client";

import React, { useState, useEffect, useCallback, Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { AppShell } from "@/components/layout/AppShell";
import { Search, ExternalLink, Loader2 } from "lucide-react";
import { api } from "@/lib/api";

function DiscoverContent() {
  const searchParams = useSearchParams();
  const [query, setQuery] = useState("");
  const [source, setSource] = useState("all");
  const [results, setResults] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);
  const [error, setError] = useState("");

  const runSearch = useCallback(async (searchQuery: string, searchSource: string) => {
    const trimmed = searchQuery.trim();
    if (!trimmed) return;

    setLoading(true);
    setSearched(true);
    setError("");
    try {
      const data = await api.discoverPapers(trimmed, searchSource, 20);
      setResults(data.results || []);
    } catch (err: any) {
      setError(err?.message || "Failed to query academic sources.");
      setResults([]);
    } finally {
      setLoading(false);
    }
  }, []);

  // Only run automatically if navigated here via header global search (?q=...)
  useEffect(() => {
    const urlQuery = searchParams?.get("q")?.trim();
    if (urlQuery) {
      setQuery(urlQuery);
      runSearch(urlQuery, "all");
    }
  }, [searchParams, runSearch]);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    runSearch(query, source);
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div>
          <span className="text-[11px] font-mono uppercase tracking-widest text-orchid-dark font-bold bg-orchid-light px-3 py-0.5 rounded-full border border-orchid">
            Federated Scholarly Retrieval
          </span>
          <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-ink tracking-tight mt-1">
            Academic Literature Discovery
          </h1>
          <p className="text-xs text-ink-muted mt-1">
            Live querying across OpenAlex, arXiv, Crossref, Semantic Scholar, PubMed, IEEE Xplore, and TinyFish AI Agent.
          </p>
        </div>

        {/* Search Controls */}
        <div className="card-editorial bg-white p-5 sm:p-6 rounded-[24px] border-2 border-ink shadow-card space-y-4">
          <form onSubmit={handleSearch} className="flex flex-col sm:flex-row gap-3">
            <div className="relative flex-1">
              <Search className="absolute left-4 top-3.5 h-4 w-4 text-orchid-dark" />
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Enter a research topic, question, or DOI..."
                className="w-full rounded-full border-2 border-ink bg-cream-surface pl-11 pr-4 py-2.5 text-xs sm:text-sm font-semibold text-ink placeholder:text-ink-muted focus:border-orchid focus:outline-none"
              />
            </div>

            <select
              value={source}
              onChange={(e) => setSource(e.target.value)}
              className="rounded-full border-2 border-ink bg-[#FAF4EA] px-4 py-2.5 text-xs font-semibold text-ink focus:border-orchid focus:outline-none shadow-sm"
            >
              <option value="all">All Sources (Federated)</option>
              <option value="openalex">OpenAlex Works API</option>
              <option value="arxiv">arXiv Preprints</option>
              <option value="crossref">Crossref Official DOIs</option>
              <option value="pubmed">PubMed Biomedical</option>
              <option value="semantic_scholar">Semantic Scholar</option>
              <option value="ieee">IEEE Xplore API</option>
              <option value="tinyfish">TinyFish AI Agent</option>
            </select>

            <button
              type="submit"
              disabled={loading || !query.trim()}
              className="btn-orchid px-7 py-2.5 text-xs font-bold shadow-sm flex items-center justify-center gap-2 border-2 border-ink hover:scale-105 transition-transform text-ink disabled:opacity-50"
            >
              {loading ? <Loader2 className="h-4 w-4 animate-spin text-ink" /> : <Search className="h-4 w-4 text-ink" />}
              <span>Search Literature</span>
            </button>
          </form>
        </div>

        {error && (
          <div className="rounded-[18px] border-2 border-ink bg-[#FAF4EA] p-4 text-xs text-ink font-semibold">
            {error}
          </div>
        )}

        {/* Results List */}
        <div className="space-y-3">
          <div className="flex items-center justify-between text-xs font-mono text-ink-muted px-1">
            <span>Results Found: <strong className="text-ink font-extrabold">{results.length}</strong></span>
            <span>Real-time Official API Data</span>
          </div>

          {loading ? (
            <div className="space-y-3 py-6">
              {[1, 2, 3, 4].map((n) => (
                <div key={n} className="h-28 rounded-[20px] bg-white animate-pulse border-2 border-ink/20" />
              ))}
            </div>
          ) : results.length === 0 ? (
            <div className="card-editorial bg-white p-12 rounded-[20px] border-2 border-ink text-center space-y-2">
              <p className="text-sm font-semibold text-ink">
                {searched ? "No matching papers found." : "Search academic literature"}
              </p>
              <p className="text-xs text-ink-muted">
                {searched
                  ? "Try broadening your query or selecting All Sources."
                  : "Enter keywords, a research question, or a DOI above to search official academic registries."}
              </p>
            </div>
          ) : (
            results.map((p, idx) => (
              <div
                key={idx}
                className="card-editorial bg-white p-5 rounded-[20px] border-2 border-ink shadow-sm hover:border-orchid transition-all flex flex-col md:flex-row md:items-center justify-between gap-4"
              >
                <div className="space-y-2 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-heading text-sm font-bold text-ink">
                      {p.title}
                    </span>
                    <span className="rounded-full bg-orchid/20 border border-orchid px-2.5 py-0.5 text-[9px] font-mono text-ink font-bold">
                      {p.primary_source}
                    </span>
                    {p.is_open_access && (
                      <span className="rounded-full bg-white border border-ink px-2.5 py-0.5 text-[9px] font-mono text-ink font-bold">
                        Open Access
                      </span>
                    )}
                  </div>

                  <p className="text-xs text-ink-muted leading-relaxed line-clamp-2">
                    {p.abstract || "Abstract metadata preview not supplied by publisher."}
                  </p>

                  <div className="flex flex-wrap items-center gap-3 text-[11px] font-mono text-ink-muted">
                    <span>Year: {p.publication_year || "N/A"}</span>
                    <span>&bull;</span>
                    <span>Venue: {p.venue || "Academic Publication"}</span>
                    <span>&bull;</span>
                    <span className="text-orchid-dark font-bold">Citations: {p.citation_count || 0}</span>
                    {p.doi && (
                      <>
                        <span>&bull;</span>
                        <span className="text-ink-muted truncate max-w-xs">DOI: {p.doi}</span>
                      </>
                    )}
                  </div>
                </div>

                <div className="flex items-center gap-2 shrink-0">
                  {p.landing_page_url && (
                    <a
                      href={p.landing_page_url}
                      target="_blank"
                      rel="noreferrer"
                      className="btn-outline-ink px-3.5 py-1.5 text-xs font-bold flex items-center gap-1"
                    >
                      <span>Publisher</span>
                      <ExternalLink className="h-3 w-3" />
                    </a>
                  )}
                  {p.pdf_url && (
                    <a
                      href={p.pdf_url}
                      target="_blank"
                      rel="noreferrer"
                      className="btn-ink px-4 py-1.5 text-xs font-bold flex items-center gap-1 shadow-sm"
                    >
                      <span>PDF</span>
                      <ExternalLink className="h-3 w-3 text-orchid" />
                    </a>
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </AppShell>
  );
}

export default function DiscoverPage() {
  return (
    <Suspense fallback={<div className="py-24 text-center text-xs font-mono text-ink-muted">Loading literature search...</div>}>
      <DiscoverContent />
    </Suspense>
  );
}
