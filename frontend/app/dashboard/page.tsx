"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { AppShell } from "@/components/layout/AppShell";
import {
  Sparkles,
  BookOpen,
  Compass,
  Lightbulb,
  FileText,
  ArrowRight,
  Layers,
  ChevronRight,
  Plus,
} from "lucide-react";
import { api } from "@/lib/api";
import { useAppStore } from "@/lib/store";

export default function DashboardPage() {
  const router = useRouter();
  const { user, setActiveProject } = useAppStore();
  const [topicInput, setTopicInput] = useState("");
  const [stats, setStats] = useState({
    active_projects: 0,
    papers_collected: 0,
    papers_analyzed: 0,
    opportunities_discovered: 0,
  });
  const [recentProjects, setRecentProjects] = useState<any[]>([]);
  const [activities, setActivities] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .getDashboardStats()
      .then((data) => {
        if (data.stats) setStats(data.stats);
        if (data.recent_projects) setRecentProjects(data.recent_projects);
        if (data.activities) setActivities(data.activities);
      })
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (topicInput.trim()) {
      router.push(`/research/new?topic=${encodeURIComponent(topicInput.trim())}`);
    } else {
      router.push("/research/new");
    }
  };

  // Derive recommended exploration areas strictly from user's configured interests
  const userInterests = user?.profile?.research_interests?.filter(Boolean) || [];
  const userDomain = user?.profile?.primary_domain || "Computer Science & AI";

  return (
    <AppShell>
      <div className="space-y-10 pb-10">
        {/* Welcome Section */}
        <div className="space-y-1">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white border border-ink text-[11px] font-mono font-bold text-ink mb-1">
            <span className="w-2 h-2 rounded-full bg-orchid animate-ping" />
            <span>Research Workspace</span>
          </div>
          <h1 className="font-heading font-extrabold text-3xl sm:text-4xl text-ink tracking-tight">
            Welcome back{user?.full_name ? `, ${user.full_name.split(" ")[0]}` : ""}. What are we researching today?
          </h1>
          <p className="text-sm text-ink-muted">
            {user?.profile?.institution
              ? `${user.profile.institution} • ${userDomain}`
              : userDomain}
          </p>
        </div>

        {/* Research Inquiry Seed Card */}
        <div className="card-editorial bg-white p-6 sm:p-8 rounded-[24px] border-2 border-ink shadow-card space-y-4">
          <div className="flex items-center justify-between">
            <span className="text-xs font-mono font-bold uppercase tracking-wider text-ink-muted">
              New Research Inquiry
            </span>
            <span className="text-[11px] font-mono text-orchid-dark font-semibold">
              OpenAlex • arXiv • Crossref • PubMed
            </span>
          </div>

          <form onSubmit={handleSearchSubmit} className="flex flex-col sm:flex-row gap-3">
            <div className="relative flex-1">
              <Compass className="absolute left-4 top-3.5 h-5 w-5 text-orchid-dark" />
              <input
                type="text"
                value={topicInput}
                onChange={(e) => setTopicInput(e.target.value)}
                placeholder="Enter a research topic, question, or problem statement..."
                className="w-full rounded-full border-2 border-ink bg-cream-surface pl-12 pr-4 py-3 text-xs sm:text-sm font-semibold text-ink placeholder:text-ink-muted/70 focus:border-orchid focus:outline-none transition-all shadow-inner"
              />
            </div>
            <button
              type="submit"
              className="btn-ink px-8 py-3 text-xs sm:text-sm font-bold shadow-elevated flex items-center justify-center gap-2 shrink-0"
            >
              <span>Start exploring</span>
              <ArrowRight className="h-4 w-4" />
            </button>
          </form>

          {userInterests.length > 0 && (
            <div className="flex flex-wrap items-center gap-2 pt-1 text-xs text-ink-muted">
              <span className="font-medium">Your interests:</span>
              {userInterests.slice(0, 5).map((interest, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => setTopicInput(interest)}
                  className="px-3 py-1 rounded-full bg-cream-surface border border-ink/40 text-[11px] font-medium text-ink hover:border-ink hover:bg-white transition-colors"
                >
                  {interest}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Quick Action Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            {
              title: "Discover Papers",
              desc: "Federated search across OpenAlex, arXiv, Crossref & PubMed.",
              href: "/discover",
              icon: Compass,
              badge: "Federated",
            },
            {
              title: "Analyze Literature",
              desc: "Extract 17 scientific dimensions and compare methodologies.",
              href: "/library",
              icon: BookOpen,
              badge: "PyMuPDF",
            },
            {
              title: "Find Research Gaps",
              desc: "Detect voids, edge limits & contradictions in literature.",
              href: "/gap-analysis",
              icon: Sparkles,
              badge: "12 Classes",
            },
            {
              title: "Generate Opportunities",
              desc: "Create feasibility-scored research blueprints & roadmaps.",
              href: "/opportunities",
              icon: Lightbulb,
              badge: "Feasibility",
            },
          ].map((action, idx) => (
            <Link
              key={idx}
              href={action.href}
              className="card-editorial bg-white p-5 rounded-[20px] border-2 border-ink shadow-sm hover:border-orchid hover:shadow-card flex flex-col justify-between group space-y-3"
            >
              <div className="flex items-center justify-between">
                <div className="w-10 h-10 rounded-full bg-[#FAF4EA] border border-ink flex items-center justify-center group-hover:bg-orchid transition-colors">
                  <action.icon className="w-5 h-5 text-ink" />
                </div>
                <span className="text-[10px] font-mono font-bold px-2.5 py-0.5 rounded-full bg-orchid/20 border border-orchid text-ink">
                  {action.badge}
                </span>
              </div>
              <div>
                <h4 className="font-heading font-bold text-sm text-ink group-hover:text-orchid-dark transition-colors">
                  {action.title}
                </h4>
                <p className="text-[11px] text-ink-muted leading-relaxed mt-1">
                  {action.desc}
                </p>
              </div>
              <div className="flex items-center gap-1 text-xs font-bold text-ink pt-2 border-t border-cream-border">
                <span>Explore</span>
                <ChevronRight className="w-3.5 h-3.5 text-orchid-dark group-hover:translate-x-1 transition-transform" />
              </div>
            </Link>
          ))}
        </div>

        {/* Real Database Statistics Grid */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { label: "Active Projects", val: stats.active_projects ?? 0, icon: Layers },
            { label: "Papers Collected", val: stats.papers_collected ?? 0, icon: BookOpen },
            { label: "Papers Analyzed", val: stats.papers_analyzed ?? 0, icon: FileText },
            { label: "Opportunities Discovered", val: stats.opportunities_discovered ?? 0, icon: Lightbulb },
          ].map((item, idx) => (
            <motion.div
              key={idx}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4, delay: idx * 0.08 }}
              className="card-academic bg-white p-5 rounded-[20px] border-2 border-ink shadow-card flex items-center justify-between relative overflow-hidden group"
            >
              <div className="absolute top-0 left-0 right-0 h-1 bg-orchid transition-all group-hover:h-1.5" />
              <div>
                <span className="block text-[10px] font-mono uppercase tracking-wider text-ink-muted font-bold">
                  {item.label}
                </span>
                <span className="font-heading font-extrabold text-2xl sm:text-3xl text-ink tracking-tight mt-0.5 block">
                  {loading ? "–" : item.val}
                </span>
              </div>
              <div className="w-11 h-11 rounded-2xl bg-orchid/20 border-2 border-ink flex items-center justify-center group-hover:bg-orchid transition-colors">
                <item.icon className="w-5 h-5 text-ink" />
              </div>
            </motion.div>
          ))}
        </div>

        {/* Two Column Layout: Recent Projects + Real Research Activity */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          {/* Left Column: Recent Projects (7 cols) */}
          <div className="lg:col-span-7 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-heading font-bold text-lg text-ink">
                Recent Research Projects
              </h3>
              <Link
                href="/research/new"
                className="text-xs font-bold text-ink hover:text-orchid-dark flex items-center gap-1"
              >
                <span>New Project</span>
                <Plus className="w-3.5 h-3.5" />
              </Link>
            </div>

            <div className="space-y-3">
              {loading ? (
                <div className="h-28 rounded-[20px] bg-white border-2 border-ink/20 animate-pulse" />
              ) : recentProjects.length > 0 ? (
                recentProjects.map((p) => (
                  <div
                    key={p.id}
                    onClick={() => {
                      setActiveProject(p);
                      router.push(`/research/${p.id}`);
                    }}
                    className="card-editorial bg-white p-5 rounded-[20px] border-2 border-ink shadow-sm hover:border-orchid cursor-pointer transition-all space-y-3"
                  >
                    <div className="flex items-center justify-between">
                      <span className="text-[10px] font-mono uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-orchid/20 border border-orchid font-bold text-ink">
                        {p.domain || "Research"}
                      </span>
                      <span className="text-[10px] font-mono text-ink-muted">
                        Progress: {Math.round(p.progress_percentage || 0)}%
                      </span>
                    </div>

                    <div>
                      <h4 className="font-heading font-bold text-sm sm:text-base text-ink">
                        {p.title}
                      </h4>
                      <p className="text-xs text-ink-muted line-clamp-1 mt-0.5">
                        {p.question || p.problem_statement || p.topic || "Multi-agent research investigation."}
                      </p>
                    </div>

                    <div className="flex items-center justify-between pt-2 border-t border-cream-border text-xs text-ink-muted">
                      <span>Status: <strong className="text-ink capitalize">{p.status}</strong></span>
                      <span className="text-orchid-dark font-bold flex items-center gap-1">
                        Open Workspace <ArrowRight className="w-3.5 h-3.5" />
                      </span>
                    </div>
                  </div>
                ))
              ) : (
                <div className="card-editorial bg-white p-8 rounded-[20px] border-2 border-ink text-center space-y-3">
                  <p className="text-sm text-ink-muted">You have not created any research projects yet.</p>
                  <Link href="/research/new" className="btn-ink px-5 py-2.5 text-xs font-bold inline-flex items-center gap-1.5">
                    <Plus className="w-3.5 h-3.5" />
                    <span>Create Your First Project</span>
                  </Link>
                </div>
              )}
            </div>
          </div>

          {/* Right Column: Real Research Activity Timeline (5 cols) */}
          <div className="lg:col-span-5 space-y-4">
            <h3 className="font-heading font-bold text-lg text-ink">
              Research Activity
            </h3>

            <div className="card-editorial bg-white p-6 rounded-[20px] border-2 border-ink shadow-card space-y-4">
              {activities.length > 0 ? (
                <div className="relative border-l-2 border-cream-border pl-4 space-y-4 ml-2">
                  {activities.map((act, i) => (
                    <div key={act.id || i} className="relative space-y-1">
                      <span className="absolute -left-[23px] top-1 w-3 h-3 rounded-full bg-orchid border-2 border-ink" />
                      <div className="flex items-center justify-between text-[10px] font-mono text-ink-muted">
                        <span className="font-bold text-ink uppercase">
                          {(act.action_type || "activity").replace(/_/g, " ")}
                        </span>
                        <span>
                          {act.created_at ? new Date(act.created_at).toLocaleDateString() : ""}
                        </span>
                      </div>
                      <p className="text-xs text-ink-muted leading-snug">{act.description}</p>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="py-6 text-center space-y-2">
                  <p className="text-xs text-ink-muted">
                    No activity recorded for your account yet.
                  </p>
                  <p className="text-[11px] font-mono text-ink-muted/80">
                    Operations appear here as you create projects and run agents.
                  </p>
                </div>
              )}

              <div className="pt-2 border-t border-cream-border flex items-center justify-between text-xs font-mono text-ink-muted">
                <span>Pipeline Status</span>
                <span className="text-orchid-dark font-bold">10 Agents Ready</span>
              </div>
            </div>
          </div>
        </div>

        {/* Personalized Interests Section (No Fake Counts) */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-heading font-bold text-lg text-ink">
              Based on Your Research Interests
            </h3>
            <Link href="/settings" className="text-xs font-bold text-ink hover:text-orchid-dark">
              Edit interests &rarr;
            </Link>
          </div>

          {userInterests.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {userInterests.slice(0, 6).map((interest, idx) => (
                <div
                  key={idx}
                  className="card-editorial bg-white p-5 rounded-[20px] border-2 border-ink shadow-sm space-y-3 flex flex-col justify-between"
                >
                  <div className="space-y-1.5">
                    <span className="text-[10px] font-mono uppercase font-bold text-ink-muted">
                      {userDomain}
                    </span>
                    <h4 className="font-heading font-bold text-sm text-ink leading-snug">
                      {interest}
                    </h4>
                  </div>

                  <div className="pt-2 border-t border-cream-border flex items-center justify-between text-[11px] font-mono text-ink-muted">
                    <span>Configured Interest</span>
                    <Link
                      href={`/research/new?topic=${encodeURIComponent(interest)}`}
                      className="text-xs font-bold text-ink hover:text-orchid-dark flex items-center gap-1"
                    >
                      <span>Start Project</span>
                      <ArrowRight className="w-3 h-3" />
                    </Link>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="card-editorial bg-white p-6 rounded-[20px] border-2 border-ink flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="space-y-1">
                <h4 className="font-heading font-bold text-sm text-ink">
                  No research interests configured yet
                </h4>
                <p className="text-xs text-ink-muted">
                  Add your topics of interest in Settings to generate quick-launch shortcuts here.
                </p>
              </div>
              <Link href="/settings" className="btn-outline-ink px-5 py-2 text-xs font-bold shrink-0">
                Configure Profile
              </Link>
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
}
