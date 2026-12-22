"use client";

import React, { useEffect } from "react";
import { usePathname, useRouter } from "next/navigation";
import { Sidebar } from "./Sidebar";
import { Header } from "./Header";
import { useAppStore } from "@/lib/store";
import { api } from "@/lib/api";

interface AppShellProps {
  children: React.ReactNode;
}

export function AppShell({ children }: AppShellProps) {
  const router = useRouter();
  const pathname = usePathname();
  const { sidebarCollapsed, setUser, logout } = useAppStore();

  useEffect(() => {
    const token = typeof window !== "undefined" ? localStorage.getItem("jatayu_token") : null;
    if (!token) {
      if (pathname !== "/discover") {
        router.replace("/login");
      }
      return;
    }

    api
      .getMe()
      .then((data) => setUser(data))
      .catch((err) => {
        const msg = String(err?.message || "").toLowerCase();
        if (msg.includes("authentication") || msg.includes("401") || msg.includes("expired") || msg.includes("not found")) {
          logout();
          if (pathname !== "/discover") {
            router.replace("/login");
          }
        }
      });
  }, [pathname, router, setUser, logout]);

  return (
    <div className="min-h-screen bg-background text-text-primary">
      <Sidebar />
      <Header />
      <main
        className={`pt-20 pb-12 px-6 transition-all duration-300 min-h-screen ${
          sidebarCollapsed ? "pl-24" : "pl-72"
        }`}
      >
        <div className="max-w-7xl mx-auto">{children}</div>
      </main>
    </div>
  );
}
