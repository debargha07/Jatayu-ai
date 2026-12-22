"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowRight } from "lucide-react";
import { JatayuLogo } from "@/components/brand/JatayuLogo";
import { api } from "@/lib/api";
import { useAppStore } from "@/lib/store";

export default function OnboardingPage() {
  const router = useRouter();
  const { setUser } = useAppStore();
  const [institution, setInstitution] = useState("");
  const [academicLevel, setAcademicLevel] = useState("graduate_student");
  const [primaryDomain, setPrimaryDomain] = useState("Computer Science & AI");
  const [researchExperience, setResearchExperience] = useState("intermediate");
  const [citationStyle, setCitationStyle] = useState("IEEE");
  const [interests, setInterests] = useState("");

  const handleFinish = async () => {
    try {
      await api.updateProfile({
        institution: institution.trim() || null,
        academic_level: academicLevel,
        primary_domain: primaryDomain,
        research_experience: researchExperience,
        preferred_citation_style: citationStyle,
        research_interests: interests
          .split(",")
          .map((i) => i.trim())
          .filter(Boolean),
        onboarding_completed: true,
      });
      const me = await api.getMe().catch(() => null);
      if (me) setUser(me);
    } catch (e) {}
    router.push("/dashboard");
  };

  const handleSkip = async () => {
    try {
      await api.updateProfile({ onboarding_completed: true });
    } catch (e) {}
    router.push("/dashboard");
  };

  return (
    <div className="min-h-screen bg-cream text-ink flex items-center justify-center p-6 selection:bg-orchid selection:text-ink">
      <div className="w-full max-w-xl card-editorial bg-white p-8 sm:p-10 rounded-[28px] border-2 border-ink shadow-float space-y-6">
        <div className="space-y-1">
          <div className="mb-2">
            <JatayuLogo variant="compact" size="md" />
          </div>
          <h1 className="font-heading font-extrabold text-xl sm:text-2xl text-ink mt-1">
            Personalize Your Research Profile
          </h1>
          <p className="text-xs text-ink-muted">
            Optional preferences used to tailor search scope, citation formatting, and resource feasibility.
          </p>
        </div>

        <div className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-bold text-ink mb-1.5">Primary Academic Domain</label>
              <select
                value={primaryDomain}
                onChange={(e) => setPrimaryDomain(e.target.value)}
                className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs font-semibold text-ink focus:border-orchid focus:outline-none"
              >
                <option value="Computer Science & AI">Computer Science &amp; Artificial Intelligence</option>
                <option value="Biomedical & Neural Engineering">Biomedical &amp; Neural Engineering</option>
                <option value="Physics & Complex Systems">Physics &amp; Complex Systems</option>
                <option value="Robotics & Autonomous Systems">Robotics &amp; Autonomous Systems</option>
                <option value="Cognitive Neuroscience">Cognitive Neuroscience</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-bold text-ink mb-1.5">Institution / Lab (Optional)</label>
              <input
                type="text"
                value={institution}
                onChange={(e) => setInstitution(e.target.value)}
                placeholder="e.g. University or Research Lab"
                className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs font-medium text-ink focus:border-orchid focus:outline-none"
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-bold text-ink mb-1.5">Academic Level</label>
              <select
                value={academicLevel}
                onChange={(e) => setAcademicLevel(e.target.value)}
                className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs font-semibold text-ink focus:border-orchid focus:outline-none"
              >
                <option value="undergraduate">Undergraduate Scholar</option>
                <option value="graduate_student">Graduate Student (Masters)</option>
                <option value="phd">PhD Scholar</option>
                <option value="postdoc">Postdoctoral Fellow</option>
                <option value="faculty">Principal Investigator / Faculty</option>
                <option value="industry">Industry R&amp;D Researcher</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-bold text-ink mb-1.5">Experience Level</label>
              <select
                value={researchExperience}
                onChange={(e) => setResearchExperience(e.target.value)}
                className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs font-semibold text-ink focus:border-orchid focus:outline-none"
              >
                <option value="beginner">Beginner</option>
                <option value="intermediate">Intermediate</option>
                <option value="advanced">Advanced</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs font-bold text-ink mb-1.5">Preferred Citation Format</label>
            <select
              value={citationStyle}
              onChange={(e) => setCitationStyle(e.target.value)}
              className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs font-mono font-bold text-ink focus:border-orchid focus:outline-none"
            >
              <option value="IEEE">IEEE Reference Standard</option>
              <option value="APA">APA 7th Edition</option>
              <option value="BibTeX">BibTeX / LaTeX</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-bold text-ink mb-1.5">Research Interests (Comma-separated)</label>
            <input
              type="text"
              value={interests}
              onChange={(e) => setInterests(e.target.value)}
              placeholder="e.g. Computer Vision, Materials Science, Biomedical Signals"
              className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs text-ink font-medium focus:border-orchid focus:outline-none"
            />
          </div>
        </div>

        <div className="flex items-center justify-between pt-4 border-t border-cream-border">
          <button
            type="button"
            onClick={handleSkip}
            className="text-xs text-ink-muted hover:text-ink font-bold"
          >
            Skip for now
          </button>

          <button
            type="button"
            onClick={handleFinish}
            className="btn-ink px-7 py-3 text-xs font-bold shadow-elevated flex items-center gap-2"
          >
            <span>Enter Research Studio</span>
            <ArrowRight className="h-4 w-4 text-orchid" />
          </button>
        </div>
      </div>
    </div>
  );
}
