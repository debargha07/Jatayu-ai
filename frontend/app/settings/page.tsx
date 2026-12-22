"use client";

import React, { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/AppShell";
import {
  Settings,
  ShieldCheck,
  Key,
  User,
  CheckCircle2,
  AlertCircle,
  Save,
  Sparkles,
  FileCode,
  Check,
  Globe,
  Cpu,
  LogOut,
} from "lucide-react";
import { api } from "@/lib/api";
import { useAppStore } from "@/lib/store";

export default function SettingsPage() {
  const router = useRouter();
  const { setUser, logout } = useAppStore();
  const [fullName, setFullName] = useState("");
  const [institution, setInstitution] = useState("");
  const [academicLevel, setAcademicLevel] = useState("graduate_student");
  const [primaryDomain, setPrimaryDomain] = useState("Computer Science & AI");
  const [citationStyle, setCitationStyle] = useState("IEEE");
  const [interests, setInterests] = useState("");

  const [savedSuccess, setSavedSuccess] = useState(false);
  const [keyStatus, setKeyStatus] = useState<any>(null);

  useEffect(() => {
    api.getMe()
      .then((data) => {
        if (data.full_name) setFullName(data.full_name);
        if (data.profile) {
          setInstitution(data.profile.institution || "");
          setAcademicLevel(data.profile.academic_level || "graduate_student");
          setPrimaryDomain(data.profile.primary_domain || "Computer Science & AI");
          setCitationStyle(data.profile.preferred_citation_style || "IEEE");
          setInterests((data.profile.research_interests || []).join(", "));
        }
      })
      .catch(() => { });

    api.getSettingsStatus()
      .then((status) => setKeyStatus(status))
      .catch(() => { });
  }, []);

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.updateProfile({
        full_name: fullName,
        institution,
        academic_level: academicLevel,
        primary_domain: primaryDomain,
        preferred_citation_style: citationStyle,
        research_interests: interests
          .split(",")
          .map((i) => i.trim())
          .filter(Boolean),
      });
      const updatedMe = await api.getMe().catch(() => null);
      if (updatedMe) setUser(updatedMe);
      setSavedSuccess(true);
      setTimeout(() => setSavedSuccess(false), 3000);
    } catch (err: any) {
      alert(`Save failed: ${err.message}`);
    }
  };

  return (
    <AppShell>
      <div className="max-w-4xl mx-auto space-y-8 pb-12">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <span className="text-[11px] font-mono uppercase tracking-widest text-orchid-dark font-bold bg-orchid-light px-3 py-0.5 rounded-full border border-orchid">
              Configuration
            </span>
            <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-ink tracking-tight mt-1">
              Settings &amp; Research Profile
            </h1>
            <p className="text-xs text-ink-muted mt-1">
              Manage your scientific credentials, preferred citation styles, and environment integrations.
            </p>
          </div>
          <button
            type="button"
            onClick={() => {
              logout();
              router.push("/login");
            }}
            className="btn-outline-ink px-4 py-2 text-xs font-bold flex items-center gap-1.5 self-start sm:self-auto"
          >
            <LogOut className="h-3.5 w-3.5" />
            <span>Sign Out</span>
          </button>
        </div>

        {/* Academic Profile Card */}
        <form onSubmit={handleSaveProfile} className="card-editorial bg-white p-6 sm:p-8 rounded-[24px] border-2 border-ink shadow-card space-y-6">
          <div className="flex items-center gap-3 pb-3 border-b border-cream-border">
            <User className="h-5 w-5 text-orchid-dark" />
            <h2 className="font-heading font-extrabold text-base text-ink">Academic Profile</h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-bold text-ink mb-1.5">Full Name</label>
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs text-ink font-semibold focus:border-orchid focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-bold text-ink mb-1.5">Primary Institution / Laboratory</label>
              <input
                type="text"
                value={institution}
                onChange={(e) => setInstitution(e.target.value)}
                placeholder="e.g. Stanford University / Biosignal Lab"
                className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs text-ink placeholder:text-ink-muted/70 focus:border-orchid focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-bold text-ink mb-1.5">Academic Level</label>
              <select
                value={academicLevel}
                onChange={(e) => setAcademicLevel(e.target.value)}
                className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs text-ink font-semibold focus:border-orchid focus:outline-none"
              >
                <option value="undergraduate">Undergraduate Student</option>
                <option value="graduate_student">Graduate Student (Masters)</option>
                <option value="phd">PhD Scholar</option>
                <option value="postdoc">Postdoctoral Fellow</option>
                <option value="faculty">Professor / Principal Investigator</option>
                <option value="industry">Industry R&amp;D Researcher</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-bold text-ink mb-1.5">Preferred Citation Format</label>
              <select
                value={citationStyle}
                onChange={(e) => setCitationStyle(e.target.value)}
                className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs text-ink font-mono font-bold focus:border-orchid focus:outline-none"
              >
                <option value="IEEE">IEEE Reference Standard</option>
                <option value="APA">APA 7th Edition</option>
                <option value="BibTeX">BibTeX / LaTeX</option>
              </select>
            </div>
            <div className="sm:col-span-2">
              <label className="block text-xs font-bold text-ink mb-1.5">Research Interests (Comma-separated)</label>
              <input
                type="text"
                value={interests}
                onChange={(e) => setInterests(e.target.value)}
                placeholder="e.g. Computer Vision, Materials Science, Biomedical Signals"
                className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs text-ink placeholder:text-ink-muted/70 focus:border-orchid focus:outline-none"
              />
            </div>
          </div>

          <div className="flex items-center justify-between pt-3 border-t border-cream-border">
            {savedSuccess && (
              <span className="text-xs font-bold text-ink flex items-center gap-1.5">
                <CheckCircle2 className="h-4 w-4 text-orchid-dark" />
                Profile changes saved!
              </span>
            )}
            <button
              type="submit"
              className="btn-ink ml-auto px-6 py-2.5 text-xs font-bold shadow-sm flex items-center gap-1.5"
            >
              <Save className="h-4 w-4 text-orchid" />
              <span>Save Profile Changes</span>
            </button>
          </div>
        </form>

        {/* System Environment API Integrations (.env Loaded) */}
        <div className="card-editorial bg-white p-6 sm:p-8 rounded-[24px] border-2 border-ink shadow-card space-y-6">
          <div className="flex items-center justify-between pb-3 border-b border-cream-border">
            <div className="flex items-center gap-3">
              <Key className="h-5 w-5 text-orchid-dark" />
              <div>
                <h2 className="font-heading font-extrabold text-base text-ink">
                  Environment API Integrations
                </h2>
                <p className="text-xs text-ink-muted">
                  Managed strictly via your server <code className="font-mono font-bold text-ink bg-cream-surface px-1.5 py-0.5 rounded border border-ink/30">.env</code> file. No manual UI prompt required.
                </p>
              </div>
            </div>
            <span className="text-[10px] font-mono text-ink-muted bg-white border border-ink px-2.5 py-1 rounded-full shadow-xs">
              System Source: .env
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* TinyFish AI Agent Integration */}
            <div className="p-5 rounded-[20px] border-2 border-ink bg-[#FAF4EA] flex flex-col justify-between space-y-3">
              <div className="space-y-1.5">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Globe className="h-4 w-4 text-orchid-dark" />
                    <span className="font-heading text-xs font-bold text-ink">TinyFish AI Agent</span>
                  </div>
                  <span className={`rounded-full border px-2.5 py-0.5 text-[9px] font-mono font-bold ${keyStatus?.tinyfish_configured
                      ? "bg-white border-ink text-ink font-extrabold"
                      : "bg-orchid/30 border-orchid text-ink"
                    }`}>
                    {keyStatus?.tinyfish_configured ? "Connected & Active (.env)" : "Ready for .env Key"}
                  </span>
                </div>
                <p className="text-[11px] text-ink-muted leading-relaxed">
                  Autonomous web-agent that retrieves academic preprints, lab manuscripts, and research papers from open scientific repositories.
                </p>
              </div>

              <div className="pt-2 border-t border-cream-border flex items-center justify-between text-[10px] font-mono text-ink-muted">
                <span>Key Variable:</span>
                <code className="text-ink font-bold">TINYFISH_API_KEY</code>
              </div>
            </div>

            {/* Google Gemini API */}
            <div className="p-5 rounded-[20px] border-2 border-ink bg-[#FAF4EA] flex flex-col justify-between space-y-3">
              <div className="space-y-1.5">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Cpu className="h-4 w-4 text-orchid-dark" />
                    <span className="font-heading text-xs font-bold text-ink">Google Gemini API</span>
                  </div>
                  <span className={`rounded-full border px-2.5 py-0.5 text-[9px] font-mono font-bold ${keyStatus?.gemini_configured
                      ? "bg-white border-ink text-ink font-extrabold"
                      : "bg-orchid/30 border-orchid text-ink"
                    }`}>
                    {keyStatus?.gemini_configured ? "Configured (.env)" : "Optional (.env)"}
                  </span>
                </div>
                <p className="text-[11px] text-ink-muted leading-relaxed">
                  Powers 17-dimension scientific extraction, multi-agent reasoning, and hypothesis generation with Gemini 2.5 Flash / Pro.
                </p>
              </div>

              <div className="pt-2 border-t border-cream-border flex items-center justify-between text-[10px] font-mono text-ink-muted">
                <span>Key Variable:</span>
                <code className="text-ink font-bold">GEMINI_API_KEY</code>
              </div>
            </div>

            {/* OpenAI API */}
            <div className="p-5 rounded-[20px] border-2 border-ink bg-[#FAF4EA] flex flex-col justify-between space-y-3">
              <div className="space-y-1.5">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Sparkles className="h-4 w-4 text-orchid-dark" />
                    <span className="font-heading text-xs font-bold text-ink">OpenAI API</span>
                  </div>
                  <span className={`rounded-full border px-2.5 py-0.5 text-[9px] font-mono font-bold ${keyStatus?.openai_configured
                      ? "bg-white border-ink text-ink font-extrabold"
                      : "bg-orchid/30 border-orchid text-ink"
                    }`}>
                    {keyStatus?.openai_configured ? "Configured (.env)" : "Optional (.env)"}
                  </span>
                </div>
                <p className="text-[11px] text-ink-muted leading-relaxed">
                  Alternative model provider for GPT-4o, structured JSON function calling, and vector embeddings.
                </p>
              </div>

              <div className="pt-2 border-t border-cream-border flex items-center justify-between text-[10px] font-mono text-ink-muted">
                <span>Key Variable:</span>
                <code className="text-ink font-bold">OPENAI_API_KEY</code>
              </div>
            </div>

            {/* IEEE Xplore Official REST API */}
            <div className="p-5 rounded-[20px] border-2 border-ink bg-[#FAF4EA] flex flex-col justify-between space-y-3">
              <div className="space-y-1.5">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Globe className="h-4 w-4 text-orchid-dark" />
                    <span className="font-heading text-xs font-bold text-ink">IEEE Xplore Official API</span>
                  </div>
                  <span className={`rounded-full border px-2.5 py-0.5 text-[9px] font-mono font-bold ${keyStatus?.ieee_configured
                      ? "bg-white border-ink text-ink font-extrabold"
                      : "bg-orchid/30 border-orchid text-ink"
                    }`}>
                    {keyStatus?.ieee_configured ? "Connected & Active (.env)" : "Ready for .env Key"}
                  </span>
                </div>
                <p className="text-[11px] text-ink-muted leading-relaxed">
                  Queries IEEE journals and conference proceedings via developer.ieee.org REST API v1.
                </p>
              </div>

              <div className="pt-2 border-t border-cream-border flex items-center justify-between text-[10px] font-mono text-ink-muted">
                <span>Key Variable:</span>
                <code className="text-ink font-bold">IEEE_API_KEY</code>
              </div>
            </div>

            {/* Free Academic Registries */}
            <div className="p-5 rounded-[20px] border-2 border-ink bg-[#FAF4EA] flex flex-col justify-between space-y-3">
              <div className="space-y-1.5">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <ShieldCheck className="h-4 w-4 text-orchid-dark" />
                    <span className="font-heading text-xs font-bold text-ink">Free Academic Registries</span>
                  </div>
                  <span className="rounded-full bg-white border border-ink px-2.5 py-0.5 text-[9px] font-mono text-ink font-bold">
                    Always Active
                  </span>
                </div>
                <p className="text-[11px] text-ink-muted leading-relaxed">
                  OpenAlex, arXiv, Crossref, and PubMed do not require personal API keys. JATAYU queries their official open endpoints via polite pools automatically.
                </p>
              </div>

              <div className="pt-2 border-t border-cream-border flex items-center justify-between text-[10px] font-mono text-ink-muted">
                <span>Integrations:</span>
                <span className="text-ink font-bold">250M+ Verified Papers</span>
              </div>
            </div>
          </div>

          {/* Quick .env Guide */}
          <div className="rounded-[20px] border-2 border-ink bg-[#FAF4EA] p-5 space-y-3">
            <div className="flex items-center gap-2 text-ink font-bold text-xs">
              <FileCode className="h-4 w-4 text-orchid-dark" />
              <span>How to add your API keys directly into .env:</span>
            </div>
            <p className="text-xs text-ink-muted leading-relaxed">
              Open your project <code className="font-mono text-ink font-bold bg-white px-1.5 py-0.5 rounded border border-ink/30">.env</code> file located in the workspace root and populate your keys:
            </p>
            <div className="rounded-xl bg-ink p-4 font-mono text-xs text-cream overflow-x-auto space-y-1">
              <div className="text-ink-muted"># Paste your API keys directly in .env:</div>
              <div><span className="text-orchid">IEEE_API_KEY</span>="your-ieee-developer-api-key"</div>
              <div><span className="text-orchid">TINYFISH_API_KEY</span>="your-tinyfish-api-key"</div>
              <div><span className="text-orchid">GEMINI_API_KEY</span>="your-gemini-api-key"</div>
              <div><span className="text-orchid">OPENAI_API_KEY</span>="your-openai-api-key"</div>
            </div>
            <div className="text-[11px] text-ink-muted flex items-center gap-1.5 pt-1">
              <Check className="h-3.5 w-3.5 text-orchid-dark" />
              <span>After saving your .env file, restart your backend server. The web application will immediately detect and use your keys.</span>
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
