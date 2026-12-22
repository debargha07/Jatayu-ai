"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  Search,
  Plus,
  Layers,
  ChevronDown,
  Sparkles,
  CheckCircle2,
} from "lucide-react";
import { useAppStore } from "@/lib/store";
import { api } from "@/lib/api";

export function Header() {
  const router = useRouter();
  const { token, activeProject, setActiveProject, projects, setProjects, sidebarCollapsed } = useAppStore();
  const [searchQuery, setSearchQuery] = useState("");
  const [projectDropdownOpen, setProjectDropdownOpen] = useState(false);

  useEffect(() => {
    const currentToken = token || (typeof window !== "undefined" ? localStorage.getItem("jatayu_token") : null);
    if (!currentToken) {
      setProjects([]);
      if (activeProject) setActiveProject(null);
      return;
    }

    api.listProjects()
      .then((data) => {
        setProjects(data);
        if (data.length === 0) {
          if (activeProject) setActiveProject(null);
        } else if (!activeProject || !data.some((p) => p.id === activeProject.id)) {
          setActiveProject(data[0]);
        }
      })
      .catch(() => { });
  }, [token, setProjects, setActiveProject, activeProject]);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      router.push(`/discover?q=${encodeURIComponent(searchQuery.trim())}`);
    }
  };

  return (
    <header
      className={`fixed top-0 right-0 z-30 flex h-20 items-center justify-between border-b-2 border-ink bg-cream/95 backdrop-blur-md px-6 transition-all duration-300 ${sidebarCollapsed ? "left-20" : "left-64"
        }`}
    >
      {/* Project Switcher */}
      <div className="relative">
        <button
          onClick={() => setProjectDropdownOpen(!projectDropdownOpen)}
          className="flex items-center gap-2.5 rounded-full border-2 border-ink bg-white px-4 py-2 text-xs font-semibold text-ink shadow-sm hover:bg-cream-surface transition-all"
        >
          <Layers className="h-4 w-4 text-orchid-dark" />
          <span className="max-w-[220px] truncate">
            {activeProject ? activeProject.title : "Select Research Project"}
          </span>
          <ChevronDown className="h-3.5 w-3.5 text-ink-muted" />
        </button>

        {projectDropdownOpen && (
          <div className="absolute top-full left-0 mt-2 w-80 rounded-[20px] border-2 border-ink bg-white shadow-float p-2 z-50">
            <div className="px-3 py-2 text-[10px] uppercase font-mono tracking-wider text-ink-muted border-b border-cream-border">
              Research Projects ({projects.length})
            </div>
            <div className="max-h-56 overflow-y-auto py-1 space-y-1">
              {projects.map((p) => (
                <button
                  key={p.id}
                  onClick={() => {
                    setActiveProject(p);
                    setProjectDropdownOpen(false);
                  }}
                  className={`flex w-full items-center justify-between rounded-xl px-3 py-2.5 text-left text-xs transition-all ${activeProject?.id === p.id
                      ? "bg-orchid/30 text-ink font-bold border border-orchid"
                      : "text-ink hover:bg-cream-surface"
                    }`}
                >
                  <span className="truncate pr-2">{p.title}</span>
                  {activeProject?.id === p.id && <CheckCircle2 className="h-3.5 w-3.5 shrink-0 text-ink" />}
                </button>
              ))}
            </div>
            <div className="border-t border-cream-border pt-2 mt-1">
              <Link
                href="/research/new"
                onClick={() => setProjectDropdownOpen(false)}
                className="btn-ink flex items-center justify-center gap-2 w-full py-2 text-xs font-bold"
              >
                <Plus className="h-3.5 w-3.5" />
                <span>Create New Project</span>
              </Link>
            </div>
          </div>
        )}
      </div>

      {/* Global Academic Search Bar */}
      <form onSubmit={handleSearchSubmit} className="relative hidden md:flex items-center w-96">
        <Search className="absolute left-3.5 h-4 w-4 text-ink-muted" />
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          placeholder="Search literature across OpenAlex, arXiv, Crossref..."
          className="w-full rounded-full border-2 border-ink bg-white pl-10 pr-4 py-2 text-xs font-medium text-ink placeholder:text-ink-muted focus:border-orchid focus:outline-none transition-all shadow-sm"
        />
      </form>

      {/* Right Controls & System Status */}
      <div className="flex items-center gap-4">
        {/* Agent Cluster Status with Orchid Accent */}
        <div className="hidden lg:flex items-center gap-2 rounded-full border-2 border-ink bg-white px-3.5 py-1.5 text-[11px] font-semibold text-ink shadow-sm">
          <span className="relative flex h-2 w-2">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-orchid opacity-75"></span>
            <span className="relative inline-flex rounded-full h-2 w-2 bg-orchid"></span>
          </span>
          <span className="font-mono text-xs">10 Multi-Agents Active</span>
        </div>

        {/* Start Research Button in Orchid Pink */}
        <Link
          href="/research/new"
          className="btn-orchid hidden sm:flex items-center gap-2 px-5 py-2 text-xs font-bold border-2 border-ink shadow-sm hover:scale-105 transition-transform"
        >
          <Sparkles className="h-3.5 w-3.5 text-ink" />
          <span>New Research</span>
        </Link>
      </div>
    </header>
  );
}
