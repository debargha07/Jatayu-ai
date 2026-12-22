"use client";

import React from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  LayoutDashboard,
  Compass,
  BookOpen,
  GitGraph,
  Sparkles,
  Lightbulb,
  FileText,
  Files,
  Settings,
  ChevronLeft,
  ChevronRight,
  Plus,
  LogOut,
} from "lucide-react";
import { useAppStore } from "@/lib/store";
import { JatayuLogo } from "@/components/brand/JatayuLogo";

const navItems = [
  { name: "Dashboard", href: "/dashboard", icon: LayoutDashboard },
  { name: "Discover Papers", href: "/discover", icon: Compass },
  { name: "My Library", href: "/library", icon: BookOpen },
  { name: "Knowledge Graph", href: "/knowledge-graph", icon: GitGraph },
  { name: "Research Gaps", href: "/gap-analysis", icon: Sparkles },
  { name: "Opportunities", href: "/opportunities", icon: Lightbulb },
  { name: "Literature Review", href: "/literature-review", icon: FileText },
  { name: "Reports & Dossier", href: "/reports", icon: Files },
  { name: "Settings", href: "/settings", icon: Settings },
];

export function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const { sidebarCollapsed, toggleSidebar, activeProject, user, logout } = useAppStore();

  return (
    <aside
      className={`fixed top-0 left-0 bottom-0 z-40 flex flex-col border-r-2 border-ink bg-[#FAF4EA] transition-all duration-300 ease-in-out ${sidebarCollapsed ? "w-20" : "w-64"
        }`}
    >
      {/* Brand Header */}
      <div className="flex h-20 items-center justify-between border-b-2 border-ink px-4 bg-white/70">
        <Link href="/dashboard" className="flex items-center gap-2 overflow-hidden">
          <JatayuLogo
            variant={sidebarCollapsed ? "icon" : "compact"}
            size={sidebarCollapsed ? "sm" : "md"}
          />
        </Link>
        <button
          onClick={toggleSidebar}
          className="rounded-full p-1.5 border border-ink bg-white text-ink hover:bg-cream-surface transition-colors"
          title={sidebarCollapsed ? "Expand sidebar" : "Collapse sidebar"}
        >
          {sidebarCollapsed ? <ChevronRight className="h-3.5 w-3.5" /> : <ChevronLeft className="h-3.5 w-3.5" />}
        </button>
      </div>

      {/* Start Research Action Pill */}
      <div className="p-3">
        <Link
          href="/research/new"
          className={`btn-ink flex items-center gap-2 px-4 py-2.5 text-xs font-bold shadow-sm ${sidebarCollapsed ? "justify-center px-0 w-10 h-10 mx-auto" : "w-full"
            }`}
        >
          <Plus className="h-4 w-4 shrink-0" />
          {!sidebarCollapsed && <span>New Research</span>}
        </Link>
      </div>

      {/* Active Project Card */}
      {!sidebarCollapsed && activeProject && (
        <div className="mx-3 mb-2 rounded-[16px] bg-white p-3 border-2 border-ink shadow-sm space-y-1.5">
          <div className="flex items-center justify-between text-[10px] font-mono uppercase tracking-wider text-ink-muted">
            <span>Project In Focus</span>
            <span className="w-1.5 h-1.5 rounded-full bg-orchid animate-ping" />
          </div>
          <div className="truncate text-xs font-bold text-ink" title={activeProject.title}>
            {activeProject.title}
          </div>
          <div className="flex items-center justify-between text-[10px] text-ink-muted font-mono">
            <span className="capitalize">{activeProject.status}</span>
            <span className="font-bold text-orchid-dark">
              {Math.round(activeProject.progress_percentage || 0)}%
            </span>
          </div>
          <div className="h-1.5 w-full rounded-full bg-cream-subtle overflow-hidden border border-ink/20">
            <div
              className="h-full bg-orchid transition-all duration-500"
              style={{ width: `${activeProject.progress_percentage || 0}%` }}
            />
          </div>
        </div>
      )}

      {/* Navigation Links */}
      <nav className="flex-1 space-y-1.5 overflow-y-auto px-3 py-2">
        {navItems.map((item) => {
          const isActive =
            pathname === item.href ||
            (item.href !== "/dashboard" && Boolean(pathname?.startsWith(item.href)));

          return (
            <Link
              key={item.name}
              href={item.href}
              className={`group flex items-center gap-3 rounded-full px-3.5 py-2 text-xs font-medium transition-all ${isActive
                ? "bg-white text-ink font-bold border-2 border-ink shadow-sm ring-2 ring-orchid/30"
                : "text-ink-muted hover:bg-white/80 hover:text-ink hover:border-orchid/40"
                } ${sidebarCollapsed ? "justify-center px-0 w-10 h-10 mx-auto" : ""}`}
              title={sidebarCollapsed ? item.name : undefined}
            >
              <item.icon
                className={`h-4 w-4 shrink-0 ${isActive ? "text-orchid-dark" : "text-ink-muted group-hover:text-ink"
                  }`}
              />
              {!sidebarCollapsed && (
                <div className="flex items-center justify-between w-full">
                  <span className="truncate">{item.name}</span>
                  {isActive && <span className="w-2 h-2 rounded-full bg-orchid animate-pulse shadow-sm" />}
                </div>
              )}
            </Link>
          );
        })}
      </nav>

      {/* User Footer Profile */}
      <div className="border-t-2 border-ink p-3 bg-white/50 space-y-1.5">
        <div className={`flex items-center justify-between gap-2 rounded-[16px] p-2 hover:bg-white border border-transparent hover:border-ink transition-all ${sidebarCollapsed ? "justify-center" : ""}`}>
          <Link href="/settings" className="flex items-center gap-3 min-w-0 flex-1">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-orchid text-ink font-bold text-xs border border-ink shadow-sm">
              {user?.full_name ? user.full_name[0].toUpperCase() : "U"}
            </div>
            {!sidebarCollapsed && (
              <div className="flex flex-col truncate">
                <span className="truncate text-xs font-bold text-ink">
                  {user?.full_name || "Researcher"}
                </span>
                <span className="truncate text-[10px] font-mono text-ink-muted">
                  {user?.email || "Account Settings"}
                </span>
              </div>
            )}
          </Link>
          {!sidebarCollapsed && (
            <button
              type="button"
              onClick={() => {
                logout();
                router.push("/login");
              }}
              title="Sign out"
              className="p-1.5 rounded-lg text-ink-muted hover:text-ink hover:bg-cream-surface transition-colors shrink-0"
            >
              <LogOut className="h-3.5 w-3.5" />
            </button>
          )}
        </div>
      </div>
    </aside>
  );
}
