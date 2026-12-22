"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { ArrowRight, Compass } from "lucide-react";
import { LandingNav } from "@/components/landing/LandingNav";
import { KineticResearchDossier } from "@/components/landing/KineticResearchDossier";
import { InstitutionMarquee } from "@/components/landing/InstitutionMarquee";
import { FeatureStory } from "@/components/landing/FeatureStory";
import { ProductWalkthrough } from "@/components/landing/ProductWalkthrough";
import { StatisticsSection } from "@/components/landing/StatisticsSection";
import { ConversionBanner } from "@/components/landing/ConversionBanner";
import { LandingFooter } from "@/components/landing/LandingFooter";

export default function LandingPage() {
  const router = useRouter();
  const [heroQuery, setHeroQuery] = useState("");

  const handleHeroSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (heroQuery.trim()) {
      router.push(`/research/new?topic=${encodeURIComponent(heroQuery.trim())}`);
    } else {
      router.push("/research/new");
    }
  };

  const curatedTopics = [
    "EEG Driver Fatigue with Mamba State-Space Models",
    "Few-Shot Neuromorphic BCI Calibration",
    "Solid-State Battery Electrolyte Interface",
    "Hallucination Mitigation in Multi-Hop RAG",
  ];

  return (
    <div className="min-h-screen bg-cream text-ink font-sans flex flex-col selection:bg-orchid selection:text-ink">
      {/* SECTION 1: STICKY NAVIGATION */}
      <LandingNav />

      {/* SECTION 2: ASYMMETRIC LEFT-ALIGNED EDITORIAL HERO */}
      <section id="hero" className="relative pt-14 sm:pt-20 pb-16 sm:pb-24 overflow-hidden">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 relative z-10">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 lg:gap-12 items-center">
            {/* LEFT COLUMN: Editorial Headline, Search & Sample Queries */}
            <div className="lg:col-span-7 space-y-7 text-left">
              <motion.div
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.45 }}
                className="space-y-2"
              >
                <h1 className="font-heading font-extrabold text-4xl sm:text-5xl lg:text-[52px] xl:text-[58px] text-ink tracking-tight leading-[1.07]">
                  Literature discovery, gap analysis, and research planning.
                </h1>
                <p className="font-heading font-bold text-2xl sm:text-3xl text-orchid-dark tracking-tight">
                  From verified papers to structured blueprints.
                </p>
              </motion.div>

              <motion.p
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.45, delay: 0.1 }}
                className="font-sans text-base sm:text-lg text-ink-muted font-normal leading-relaxed max-w-2xl"
              >
                Query OpenAlex, arXiv, Crossref, and PubMed in one workspace. JATAYU parses full-text PDFs with PyMuPDF, extracts structured methodologies and limitations, and maps substantiated research gaps.
              </motion.p>

              {/* Research Topic Seed Input Box */}
              <motion.div
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.45, delay: 0.18 }}
                className="max-w-2xl space-y-3.5"
              >
                <form
                  onSubmit={handleHeroSubmit}
                  className="card-editorial bg-white p-2 sm:p-2.5 rounded-full border-2 border-ink shadow-float flex items-center gap-2 transition-all focus-within:border-orchid-dark focus-within:ring-4 focus-within:ring-orchid/20"
                >
                  <div className="pl-3 text-ink-muted">
                    <Compass className="w-5 h-5 text-orchid-dark" />
                  </div>
                  <input
                    type="text"
                    value={heroQuery}
                    onChange={(e) => setHeroQuery(e.target.value)}
                    placeholder="Enter a research topic, question, or problem statement..."
                    className="w-full bg-transparent text-xs sm:text-sm font-medium text-ink placeholder:text-ink-muted/70 focus:outline-none"
                  />
                  <button
                    type="submit"
                    className="btn-ink px-6 sm:px-7 py-3 text-xs sm:text-sm font-bold shrink-0 flex items-center gap-2 shadow-sm hover:scale-[1.02] active:scale-[0.98] transition-all"
                  >
                    <span>Start research</span>
                    <ArrowRight className="w-4 h-4 text-orchid" />
                  </button>
                </form>

                {/* Sample Query Chips */}
                <div className="flex flex-wrap items-center gap-2 pt-1">
                  <span className="text-[11px] font-mono text-ink-muted uppercase mr-1">
                    Sample topics:
                  </span>
                  {curatedTopics.map((topic, i) => (
                    <button
                      key={i}
                      type="button"
                      onClick={() => router.push(`/research/new?topic=${encodeURIComponent(topic)}`)}
                      className="px-3 py-1 rounded-full bg-white/90 border border-orchid/60 text-[11px] font-medium text-ink hover:bg-orchid hover:border-ink transition-all hover:scale-[1.02] active:scale-95 shadow-xs"
                    >
                      {topic}
                    </button>
                  ))}
                </div>
              </motion.div>
            </div>

            {/* RIGHT COLUMN: The Kinetic Research Dossier */}
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.2 }}
              className="lg:col-span-5 flex justify-center lg:justify-end"
            >
              <KineticResearchDossier />
            </motion.div>
          </div>
        </div>
      </section>

      {/* SECTION 3: INTEGRATED ACADEMIC REGISTRIES STRIP */}
      <InstitutionMarquee />

      {/* SECTION 4: CORE CAPABILITIES */}
      <FeatureStory />

      {/* SECTION 5: INTERACTIVE PRODUCT WALKTHROUGH */}
      <div id="how-it-works">
        <ProductWalkthrough />
      </div>

      {/* SECTION 6: PLATFORM SPECIFICATIONS */}
      <div id="about">
        <StatisticsSection />
      </div>

      {/* SECTION 7: FINAL BANNER */}
      <ConversionBanner />

      {/* SECTION 8: GLOBAL FOOTER */}
      <LandingFooter />
    </div>
  );
}
