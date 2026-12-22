import React from "react";
import Link from "next/link";
import { JatayuLogo } from "@/components/brand/JatayuLogo";

export function LandingFooter() {
  return (
    <footer className="w-full bg-ink text-cream border-t-2 border-ink pt-16 pb-12 select-none">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 space-y-12">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-10">
          {/* Column 1: Brand & Identity */}
          <div className="lg:col-span-2 space-y-4">
            <JatayuLogo variant="full" size="md" light />
            <p className="text-xs sm:text-sm text-cream/70 font-normal leading-relaxed max-w-sm">
              Journal Analysis, Tracking, and Academic Yield Utility. Multi-source academic discovery, full-text PDF extraction, and evidence-backed research gap analysis.
            </p>
          </div>

          {/* Column 2: Explore */}
          <div className="space-y-3">
            <h5 className="font-heading font-bold text-xs uppercase tracking-widest text-orchid">
              Explore
            </h5>
            <ul className="space-y-2 text-xs text-cream/80 font-medium">
              <li>
                <Link href="/discover" className="hover:text-orchid transition-colors">
                  Academic Discovery
                </Link>
              </li>
              <li>
                <Link href="/library" className="hover:text-orchid transition-colors">
                  Research Library
                </Link>
              </li>
              <li>
                <Link href="/knowledge-graph" className="hover:text-orchid transition-colors">
                  Knowledge Graph
                </Link>
              </li>
              <li>
                <Link href="/opportunities" className="hover:text-orchid transition-colors">
                  Research Opportunities
                </Link>
              </li>
            </ul>
          </div>

          {/* Column 3: Platform */}
          <div className="space-y-3">
            <h5 className="font-heading font-bold text-xs uppercase tracking-widest text-orchid">
              Platform
            </h5>
            <ul className="space-y-2 text-xs text-cream/80 font-medium">
              <li>
                <Link href="#features" className="hover:text-orchid transition-colors">
                  10-Agent Pipeline
                </Link>
              </li>
              <li>
                <Link href="#how-it-works" className="hover:text-orchid transition-colors">
                  How it Works
                </Link>
              </li>
              <li>
                <Link href="/reports" className="hover:text-orchid transition-colors">
                  Report Synthesis
                </Link>
              </li>
              <li>
                <Link href="/settings" className="hover:text-orchid transition-colors">
                  Integrations &amp; APIs
                </Link>
              </li>
            </ul>
          </div>

          {/* Column 4: Resources */}
          <div className="space-y-3">
            <h5 className="font-heading font-bold text-xs uppercase tracking-widest text-orchid">
              Resources
            </h5>
            <ul className="space-y-2 text-xs text-cream/80 font-medium">
              <li>
                <Link href="/dashboard" className="hover:text-orchid transition-colors">
                  Researcher Dashboard
                </Link>
              </li>
              <li>
                <Link href="/gap-analysis" className="hover:text-orchid transition-colors">
                  12-Category Gap Matrix
                </Link>
              </li>
              <li>
                <Link href="/literature-review" className="hover:text-orchid transition-colors">
                  Literature Synthesis
                </Link>
              </li>
              <li>
                <span className="text-cream/50">OpenAlex • arXiv • Crossref</span>
              </li>
            </ul>
          </div>
        </div>

        {/* Bottom Bar */}
        <div className="pt-8 border-t border-cream/15 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs font-mono text-cream/60">
          <div>
            © {new Date().getFullYear()} JATAYU Platform. Journal Analysis, Tracking, and Academic Yield Utility.
          </div>
          <div className="flex items-center gap-6">
            <span className="hover:text-orchid cursor-pointer">Privacy Policy</span>
            <span className="hover:text-orchid cursor-pointer">Terms of Research</span>
            <span className="hover:text-orchid cursor-pointer">Open Access Ethics</span>
          </div>
        </div>
      </div>
    </footer>
  );
}

