import React from "react";

const REGISTRIES = [
  "OpenAlex Works API",
  "arXiv Preprints",
  "Crossref DOI Registry",
  "PubMed / NCBI",
  "Semantic Scholar",
  "PyMuPDF Extraction",
  "ReportLab PDF Dossiers",
  "React Flow Knowledge Graphs",
];

export function InstitutionMarquee() {
  return (
    <section className="w-full bg-ink py-6 border-y-2 border-ink overflow-hidden select-none">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 mb-2 flex items-center justify-between">
        <span className="text-[11px] font-mono tracking-widest uppercase text-orchid font-bold">
          Integrated Academic Registries &amp; Pipeline Stack
        </span>
        <span className="text-[11px] font-mono text-cream/60 hidden sm:inline">
          Real metadata &amp; open-access PDFs
        </span>
      </div>

      <div className="relative w-full overflow-hidden">
        <div className="pointer-events-none absolute left-0 top-0 bottom-0 w-20 bg-gradient-to-r from-ink to-transparent z-10" />
        <div className="pointer-events-none absolute right-0 top-0 bottom-0 w-20 bg-gradient-to-l from-ink to-transparent z-10" />

        <div className="animate-marquee flex items-center gap-10 whitespace-nowrap py-1">
          {REGISTRIES.map((item, idx) => (
            <div key={`reg-1-${idx}`} className="flex items-center gap-8">
              <span className="font-heading text-sm font-semibold text-cream/90 hover:text-orchid transition-colors cursor-default">
                {item}
              </span>
              <span className="text-orchid/70 text-xs">•</span>
            </div>
          ))}
          {REGISTRIES.map((item, idx) => (
            <div key={`reg-2-${idx}`} className="flex items-center gap-8">
              <span className="font-heading text-sm font-semibold text-cream/90 hover:text-orchid transition-colors cursor-default">
                {item}
              </span>
              <span className="text-orchid/70 text-xs">•</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
