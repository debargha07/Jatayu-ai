"use client";

import React, { useState, useEffect, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { AppShell } from "@/components/layout/AppShell";
import {
  ArrowRight,
  ArrowLeft,
  Sparkles,
  Layers,
  Sliders,
  Target,
  Cpu,
  UploadCloud,
  CheckCircle2,
  Loader2,
  Clock,
  ExternalLink,
  Compass,
  Check,
} from "lucide-react";
import { api } from "@/lib/api";
import { useAppStore } from "@/lib/store";

function NewResearchContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { setActiveProject } = useAppStore();

  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [createdProjectId, setCreatedProjectId] = useState<string | null>(null);

  // Live SSE Execution state
  const [pipelineRunning, setPipelineRunning] = useState(false);
  const [currentAgent, setCurrentAgent] = useState("");
  const [stageDescription, setStageDescription] = useState("");
  const [progressPercent, setProgressPercent] = useState(0);
  const [completedStages, setCompletedStages] = useState<string[]>([]);
  const [logs, setLogs] = useState<string[]>([]);

  // Step 1: Input
  const [title, setTitle] = useState("");
  const [domain, setDomain] = useState("Computer Science & AI");
  const [topic, setTopic] = useState("");
  const [researchQuestion, setResearchQuestion] = useState("");
  const [problemStatement, setProblemStatement] = useState("");
  const [keywords, setKeywords] = useState("");
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);

  // Step 2: Scope
  const [yearStart, setYearStart] = useState(2019);
  const [yearEnd, setYearEnd] = useState(2025);
  const [maxPapers, setMaxPapers] = useState(25);
  const [minRelevance, setMinRelevance] = useState(0.6);
  const [selectedSources, setSelectedSources] = useState<string[]>([
    "OpenAlex",
    "arXiv",
    "Crossref",
    "Semantic Scholar",
    "PubMed",
    "IEEE Xplore",
  ]);

  // Step 3: Objective
  const [objective, setObjective] = useState("find_research_gaps");

  // Step 4: Resource Constraints
  const [computationalResources, setComputationalResources] = useState("single_gpu");
  const [timeAvailableMonths, setTimeAvailableMonths] = useState(6);
  const [researchExperience, setResearchExperience] = useState("intermediate");
  const [preferredLanguages, setPreferredLanguages] = useState(["Python", "PyTorch"]);

  useEffect(() => {
    const initialTopic = searchParams?.get("topic");
    if (initialTopic) {
      setTopic(initialTopic);
      setTitle(initialTopic);
    }
  }, [searchParams]);

  const toggleSource = (src: string) => {
    if (selectedSources.includes(src)) {
      if (selectedSources.length > 1) {
        setSelectedSources(selectedSources.filter((s) => s !== src));
      }
    } else {
      setSelectedSources([...selectedSources, src]);
    }
  };

  const handleLaunchProject = async () => {
    setLoading(true);
    try {
      const payload = {
        title: title.trim() || topic.trim() || "Autonomous Scientific Investigation",
        domain,
        topic: topic.trim() || title.trim(),
        research_question: researchQuestion.trim() || undefined,
        problem_statement: problemStatement.trim() || undefined,
        keywords: keywords.split(",").map((k) => k.trim()).filter(Boolean),
        objective,
        scope: {
          year_start: yearStart,
          year_end: yearEnd,
          max_papers: maxPapers,
          min_relevance_score: minRelevance,
          preferred_sources: selectedSources,
          computational_resources: computationalResources,
          time_available_months: timeAvailableMonths,
          research_experience: researchExperience,
          preferred_languages: preferredLanguages,
        },
      };

      const project = await api.createProject(payload);
      setCreatedProjectId(project.id);
      setActiveProject(project);

      // Upload PDF if attached
      if (uploadedFile) {
        await api.uploadPdf(project.id, uploadedFile).catch((e) => console.warn("Upload error:", e));
      }

      // Move to step 5: Live Execution
      setStep(5);
      setPipelineRunning(true);
      setCurrentAgent("Agent 1: Research Planner Agent");
      setStageDescription("Formulating domain ontology, synonyms, and targeted multi-source queries...");

      // Start pipeline on backend
      await api.startResearch(project.id);

      // Connect SSE events directly to backend stream (or proxy in production)
      const isLocal = typeof window !== "undefined" && (window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1");
      const sseBase = process.env.NEXT_PUBLIC_API_URL || (isLocal ? `http://${window.location.hostname}:8000/api` : "/api");
      const eventSource = new EventSource(`${sseBase}/projects/${project.id}/events`);
      eventSource.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (data.type === "STAGE_STARTED") {
            setCurrentAgent(data.agent_name);
            setStageDescription(data.description);
            setProgressPercent(data.progress_percentage);
            setLogs((prev) => [...prev, `[Running] ${data.agent_name}: ${data.description}`]);
          } else if (data.type === "STAGE_COMPLETED") {
            setCompletedStages((prev) => [...prev, data.stage]);
            setLogs((prev) => [
              ...prev,
              `[Completed] ${data.agent_name} in ${data.execution_time_ms}ms`,
            ]);
          } else if (data.type === "STAGE_ERROR") {
            setPipelineRunning(false);
            setStageDescription(`Error in ${data.agent_name}: ${data.error}`);
            setLogs((prev) => [...prev, `[Error] ${data.agent_name}: ${data.error}`]);
            eventSource.close();
          } else if (data.type === "PIPELINE_COMPLETED") {
            setProgressPercent(100);
            setPipelineRunning(false);
            setLogs((prev) => [...prev, `[Success] All 10 agents concluded successfully!`]);
            eventSource.close();
          }
        } catch (e) { }
      };

      eventSource.onerror = () => {
        eventSource.close();
      };
    } catch (err: any) {
      alert(`Failed to launch project: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <AppShell>
      <div className="max-w-4xl mx-auto py-4 space-y-8">
        {/* Step Indicator Header */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="space-y-1">
              <span className="text-[11px] font-mono uppercase tracking-widest text-orchid-dark font-bold bg-orchid-light px-3 py-0.5 rounded-full border border-orchid">
                Curiosity &amp; Inquiry Setup
              </span>
              <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-ink tracking-tight">
                Configure Autonomous Intelligence Pipeline
              </h1>
            </div>
            <span className="font-mono text-xs font-bold text-ink bg-white px-3.5 py-1.5 rounded-full border-2 border-ink shadow-sm">
              Step {step} of 5
            </span>
          </div>

          {/* Stepper Progress Bar */}
          <div className="grid grid-cols-5 gap-2.5">
            {["Input & Topic", "Search Scope", "Objective", "Constraints", "Agent Studio"].map((name, i) => (
              <div key={i} className="space-y-1.5">
                <div
                  className={`h-2 rounded-full border border-ink transition-all ${step > i + 1
                    ? "bg-ink"
                    : step === i + 1
                      ? "bg-orchid"
                      : "bg-white"
                    }`}
                />
                <span
                  className={`text-[10px] font-bold hidden sm:block ${step === i + 1 ? "text-ink" : "text-ink-muted"
                    }`}
                >
                  {name}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Step 1: Input & Topic */}
        {step === 1 && (
          <div className="card-editorial bg-white p-6 sm:p-8 rounded-[24px] border-2 border-ink shadow-card space-y-6">
            <div>
              <h2 className="font-heading font-extrabold text-lg text-ink">
                1. Research Input &amp; Problem Statement
              </h2>
              <p className="text-xs text-ink-muted mt-1">
                Specify your scientific domain, core curiosity topic, and specific hypotheses.
              </p>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-xs font-bold text-ink mb-1.5">Research Domain</label>
                <select
                  value={domain}
                  onChange={(e) => setDomain(e.target.value)}
                  className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs font-semibold text-ink focus:border-orchid focus:outline-none"
                >
                  <option value="Computer Science & AI">Computer Science & Artificial Intelligence</option>
                  <option value="Biomedical & Neural Engineering">Biomedical & Neural Engineering</option>
                  <option value="Physics & Complex Systems">Physics & Complex Systems</option>
                  <option value="Robotics & Autonomous Systems">Robotics & Autonomous Systems</option>
                  <option value="Cognitive & Neuroscience">Cognitive & Neuroscience</option>
                  <option value="Environmental & Climate Science">Environmental & Climate Science</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-bold text-ink mb-1.5">
                  Specific Research Topic <span className="text-orchid-dark">*</span>
                </label>
                <input
                  type="text"
                  value={topic}
                  onChange={(e) => {
                    setTopic(e.target.value);
                    if (!title) setTitle(e.target.value);
                  }}
                  placeholder="e.g. EEG-based driver fatigue detection using deep learning"
                  className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs sm:text-sm font-semibold text-ink placeholder:text-ink-muted/70 focus:border-orchid focus:outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-ink mb-1.5">Project Title</label>
                <input
                  type="text"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="Formal Title for the Dossier"
                  className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs text-ink placeholder:text-ink-muted/70 focus:border-orchid focus:outline-none font-medium"
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-ink mb-1.5">
                  Research Question (Optional)
                </label>
                <textarea
                  value={researchQuestion}
                  onChange={(e) => setResearchQuestion(e.target.value)}
                  rows={2}
                  placeholder="e.g. How can cross-subject generalization be improved when dealing with noisy ambulatory EEG signals?"
                  className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs text-ink placeholder:text-ink-muted/70 focus:border-orchid focus:outline-none leading-relaxed"
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-ink mb-1.5">
                  Keywords (Comma separated)
                </label>
                <input
                  type="text"
                  value={keywords}
                  onChange={(e) => setKeywords(e.target.value)}
                  placeholder="EEG, Driver Fatigue, Domain Adaptation, Transformers"
                  className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs font-mono text-ink placeholder:text-ink-muted/70 focus:border-orchid focus:outline-none"
                />
              </div>

              {/* Upload Initial Paper */}
              <div className="border-2 border-dashed border-ink/40 rounded-[18px] p-5 bg-[#FAF4EA] text-center space-y-2">
                <UploadCloud className="h-6 w-6 text-orchid-dark mx-auto" />
                <div className="text-xs font-bold text-ink">Upload Baseline Paper (Optional PDF)</div>
                <p className="text-[11px] text-ink-muted max-w-sm mx-auto">
                  Our PyMuPDF engine extracts sections, mathematical formulations, and limitations into the project.
                </p>
                <input
                  type="file"
                  accept=".pdf"
                  onChange={(e) => setUploadedFile(e.target.files?.[0] || null)}
                  className="text-xs text-ink file:btn-ink file:rounded-full file:px-4 file:py-1.5 file:border-0 file:text-xs file:mr-3 cursor-pointer pt-1"
                />
                {uploadedFile && (
                  <div className="text-xs font-mono font-bold text-orchid-dark">
                    Attached: {uploadedFile.name}
                  </div>
                )}
              </div>
            </div>

            <div className="flex justify-end pt-4 border-t border-cream-border">
              <button
                onClick={() => setStep(2)}
                disabled={!topic.trim()}
                className="btn-ink px-7 py-3 text-xs font-bold flex items-center gap-2 shadow-sm disabled:opacity-50"
              >
                <span>Continue to Scope</span>
                <ArrowRight className="h-4 w-4" />
              </button>
            </div>
          </div>
        )}

        {/* Step 2: Search Scope */}
        {step === 2 && (
          <div className="card-editorial bg-white p-6 sm:p-8 rounded-[24px] border-2 border-ink shadow-card space-y-6">
            <div>
              <h2 className="font-heading font-extrabold text-lg text-ink">
                2. Academic Retrieval Scope
              </h2>
              <p className="text-xs text-ink-muted mt-1">
                Configure sources, publication years, and collection thresholds.
              </p>
            </div>

            <div className="space-y-5">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-bold text-ink mb-1.5">Publication Year Start</label>
                  <input
                    type="number"
                    value={yearStart}
                    onChange={(e) => setYearStart(parseInt(e.target.value) || 2018)}
                    className="w-full rounded-xl border-2 border-ink bg-cream-surface px-3.5 py-2 text-xs font-mono text-ink focus:border-orchid focus:outline-none"
                  />
                </div>
                <div>
                  <label className="block text-xs font-bold text-ink mb-1.5">Publication Year End</label>
                  <input
                    type="number"
                    value={yearEnd}
                    onChange={(e) => setYearEnd(parseInt(e.target.value) || 2025)}
                    className="w-full rounded-xl border-2 border-ink bg-cream-surface px-3.5 py-2 text-xs font-mono text-ink focus:border-orchid focus:outline-none"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-bold text-ink mb-2">Preferred Academic Registries</label>
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                  {["OpenAlex", "arXiv", "Crossref", "Semantic Scholar", "PubMed", "IEEE Xplore"].map((src) => {
                    const isSelected = selectedSources.includes(src);
                    return (
                      <button
                        key={src}
                        type="button"
                        onClick={() => toggleSource(src)}
                        className={`flex items-center justify-between p-3 rounded-xl border-2 text-xs transition-all ${isSelected
                          ? "border-ink bg-orchid text-ink font-bold shadow-sm"
                          : "border-cream-border bg-[#FAF4EA] text-ink hover:border-ink"
                          }`}
                      >
                        <span>{src}</span>
                        {isSelected && <CheckCircle2 className="h-4 w-4 text-ink shrink-0" />}
                      </button>
                    );
                  })}
                </div>
              </div>

              <div>
                <div className="flex justify-between text-xs font-bold text-ink mb-1.5">
                  <span>Target Paper Limit</span>
                  <span className="font-mono text-orchid-dark">{maxPapers} papers</span>
                </div>
                <input
                  type="range"
                  min="10"
                  max="50"
                  step="5"
                  value={maxPapers}
                  onChange={(e) => setMaxPapers(parseInt(e.target.value))}
                  className="w-full accent-ink cursor-pointer"
                />
              </div>
            </div>

            <div className="flex justify-between pt-4 border-t border-cream-border">
              <button
                onClick={() => setStep(1)}
                className="btn-outline-ink px-5 py-2 text-xs font-bold flex items-center gap-1.5"
              >
                <ArrowLeft className="h-4 w-4" />
                <span>Back</span>
              </button>
              <button
                onClick={() => setStep(3)}
                className="btn-ink px-7 py-3 text-xs font-bold flex items-center gap-2 shadow-sm"
              >
                <span>Continue to Objectives</span>
                <ArrowRight className="h-4 w-4" />
              </button>
            </div>
          </div>
        )}

        {/* Step 3: Research Objective */}
        {step === 3 && (
          <div className="card-editorial bg-white p-6 sm:p-8 rounded-[24px] border-2 border-ink shadow-card space-y-6">
            <div>
              <h2 className="font-heading font-extrabold text-lg text-ink">
                3. Primary Research Objective
              </h2>
              <p className="text-xs text-ink-muted mt-1">
                Select the inquiry mode that directs agent synthesis and opportunity ranking.
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
              {[
                { id: "find_research_gaps", title: "Find Research Gaps", desc: "Isolate unaddressed limitations, contradictory findings & edge omissions." },
                { id: "literature_review", title: "Literature Review Synthesis", desc: "Thematic and chronological synthesis across competing methodologies." },
                { id: "compare_methodologies", title: "Compare Methodologies", desc: "Construct structured benchmark matrix of architectures & metrics." },
                { id: "discover_direction", title: "Discover New Direction", desc: "Formulate novel, highly-differentiated proposals with novelty checks." },
                { id: "implementation_opportunities", title: "Implementation Opportunities", desc: "Prioritize viable projects matching specific hardware constraints." },
                { id: "explore_domain", title: "Explore Entire Domain", desc: "Broad survey mapping foundational papers & ontological graph." },
              ].map((obj) => (
                <button
                  key={obj.id}
                  type="button"
                  onClick={() => setObjective(obj.id)}
                  className={`text-left p-4 rounded-[16px] border-2 transition-all ${objective === obj.id
                    ? "border-ink bg-orchid text-ink shadow-card font-bold"
                    : "border-cream-border bg-[#FAF4EA] hover:border-ink"
                    }`}
                >
                  <div className="font-heading text-xs font-bold text-ink mb-1 flex items-center justify-between">
                    <span>{obj.title}</span>
                    {objective === obj.id && <CheckCircle2 className="h-4 w-4 text-ink shrink-0" />}
                  </div>
                  <p className="text-[11px] text-ink-muted leading-relaxed">{obj.desc}</p>
                </button>
              ))}
            </div>

            <div className="flex justify-between pt-4 border-t border-cream-border">
              <button
                onClick={() => setStep(2)}
                className="btn-outline-ink px-5 py-2 text-xs font-bold flex items-center gap-1.5"
              >
                <ArrowLeft className="h-4 w-4" />
                <span>Back</span>
              </button>
              <button
                onClick={() => setStep(4)}
                className="btn-ink px-7 py-3 text-xs font-bold flex items-center gap-2 shadow-sm"
              >
                <span>Continue to Resource Constraints</span>
                <ArrowRight className="h-4 w-4" />
              </button>
            </div>
          </div>
        )}

        {/* Step 4: Resource Constraints */}
        {step === 4 && (
          <div className="card-editorial bg-white p-6 sm:p-8 rounded-[24px] border-2 border-ink shadow-card space-y-6">
            <div>
              <h2 className="font-heading font-extrabold text-lg text-ink">
                4. Resource Constraints &amp; Feasibility Profile
              </h2>
              <p className="text-xs text-ink-muted mt-1">
                Our opportunity generator uses these parameters to tailor feasibility scorecards.
              </p>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-xs font-bold text-ink mb-1.5">Available Computational Resources</label>
                <select
                  value={computationalResources}
                  onChange={(e) => setComputationalResources(e.target.value)}
                  className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs text-ink focus:border-orchid focus:outline-none"
                >
                  <option value="cpu_only">CPU Only (Lightweight / Edge focus)</option>
                  <option value="single_gpu">Single Consumer GPU (RTX 3080/4090, Colab T4)</option>
                  <option value="multi_gpu">Multi-GPU Workstation / Server</option>
                  <option value="cluster">High-Performance Compute Cluster (HPC / Multi-node A100)</option>
                </select>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-bold text-ink mb-1.5">Time Available</label>
                  <select
                    value={timeAvailableMonths}
                    onChange={(e) => setTimeAvailableMonths(parseInt(e.target.value) || 6)}
                    className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs font-mono text-ink focus:border-orchid focus:outline-none"
                  >
                    <option value={3}>3 Months (Rapid Thesis / Course Project)</option>
                    <option value={6}>6 Months (Conference Track Publication)</option>
                    <option value={12}>12 Months (Comprehensive Journal Article)</option>
                    <option value={24}>24+ Months (Doctoral Dissertation)</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-bold text-ink mb-1.5">Researcher Experience</label>
                  <select
                    value={researchExperience}
                    onChange={(e) => setResearchExperience(e.target.value)}
                    className="w-full rounded-xl border-2 border-ink bg-cream-surface px-4 py-2.5 text-xs text-ink focus:border-orchid focus:outline-none"
                  >
                    <option value="beginner">Beginner / Undergraduate Scholar</option>
                    <option value="intermediate">Intermediate / Masters &amp; Pre-doc</option>
                    <option value="advanced">Advanced / PhD Candidate &amp; Lab Lead</option>
                  </select>
                </div>
              </div>
            </div>

            <div className="flex justify-between pt-4 border-t border-cream-border">
              <button
                onClick={() => setStep(3)}
                className="btn-outline-ink px-5 py-2 text-xs font-bold flex items-center gap-1.5"
              >
                <ArrowLeft className="h-4 w-4" />
                <span>Back</span>
              </button>
              <button
                onClick={handleLaunchProject}
                disabled={loading}
                className="btn-orchid px-8 py-3 text-xs font-bold shadow-elevated flex items-center gap-2 border-2 border-ink hover:scale-105 transition-transform"
              >
                {loading ? <Loader2 className="h-4 w-4 animate-spin text-ink" /> : <Sparkles className="h-4 w-4 text-ink" />}
                <span>Launch Autonomous Agents</span>
              </button>
            </div>
          </div>
        )}

        {/* Step 5: Live Agent Execution & Studio */}
        {step === 5 && (
          <div className="card-editorial bg-white p-6 sm:p-8 rounded-[24px] border-2 border-ink shadow-float space-y-6">
            <div className="flex items-center justify-between pb-4 border-b border-cream-border">
              <div className="flex items-center gap-3">
                <div className="w-12 h-12 rounded-full bg-orchid border-2 border-ink flex items-center justify-center text-ink shadow-sm">
                  <Compass className={`h-6 w-6 ${pipelineRunning ? "animate-spin" : ""}`} />
                </div>
                <div>
                  <h2 className="font-heading font-extrabold text-lg text-ink">
                    {pipelineRunning ? "Autonomous Agent Swarm Active" : "Investigation Concluded"}
                  </h2>
                  <p className="text-xs text-ink-muted">
                    {currentAgent || "All 10 research agents finished successfully"}
                  </p>
                </div>
              </div>

              {createdProjectId && (
                <button
                  onClick={() => router.push(`/research/${createdProjectId}`)}
                  className="btn-ink px-5 py-2 text-xs font-bold shadow-sm flex items-center gap-1.5"
                >
                  <span>Open Full Workspace</span>
                  <ExternalLink className="h-3.5 w-3.5 text-orchid" />
                </button>
              )}
            </div>

            {/* Pipeline Stage Summary Pill Bar */}
            <div className="rounded-[18px] bg-[#FAF4EA] border-2 border-ink p-4 flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-orchid animate-ping" />
                <span className="font-heading font-bold text-xs text-ink uppercase tracking-wider">
                  Autonomous Swarm Pipeline Active
                </span>
              </div>
              <div className="flex items-center gap-2 font-mono text-[11px] text-ink-muted">
                <span className="px-2.5 py-1 rounded-full bg-white border border-ink text-ink font-semibold">
                  Literature Ingested
                </span>
                <span>&rarr;</span>
                <span className="px-2.5 py-1 rounded-full bg-ink text-cream font-bold">
                  10-Agent Swarm
                </span>
                <span>&rarr;</span>
                <span className="px-2.5 py-1 rounded-full bg-orchid border border-ink text-ink font-bold">
                  Gaps &amp; Blueprints
                </span>
              </div>
            </div>

            {/* Real Progress Bar */}
            <div className="space-y-1.5">
              <div className="flex justify-between text-xs font-mono">
                <span className="text-ink-muted truncate pr-2">{stageDescription}</span>
                <span className="text-ink font-extrabold">{Math.round(progressPercent)}%</span>
              </div>
              <div className="h-2.5 w-full rounded-full bg-cream-subtle overflow-hidden border-2 border-ink">
                <div
                  className="h-full bg-orchid transition-all duration-700 ease-out"
                  style={{ width: `${progressPercent}%` }}
                />
              </div>
            </div>

            {/* Agent Timeline */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5 pt-2">
              {[
                { key: "research_planning", label: "Agent 1: Research Planner", desc: "Ontology & multi-queries" },
                { key: "academic_discovery", label: "Agent 2: Academic Discovery", desc: "OpenAlex, arXiv, Crossref" },
                { key: "paper_ranking", label: "Agent 3: Paper Ranking", desc: "Deduplication & relevance" },
                { key: "paper_extraction", label: "Agent 4: Paper Extraction", desc: "PyMuPDF text & chunks" },
                { key: "paper_analysis", label: "Agent 5: Paper Analysis", desc: "17 scientific dimensions" },
                { key: "cross_paper_synthesis", label: "Agent 6: Cross Synthesis", desc: "Methodology matrix" },
                { key: "gap_detection", label: "Agent 7: Gap Detection", desc: "12 academic gap classes" },
                { key: "opportunity_generation", label: "Agent 8: Opportunity Generator", desc: "Tiered proposals" },
                { key: "novelty_validation", label: "Agent 9: Novelty Validator", desc: "Prior art verification" },
                { key: "final_report", label: "Agent 10: Final Dossier", desc: "Report & blueprints" },
              ].map((ag, i) => {
                const isCompleted = completedStages.includes(ag.key);
                const isCurrent = currentAgent.includes(ag.label.split(":")[0]);
                return (
                  <div
                    key={ag.key}
                    className={`flex items-center gap-3 p-3 rounded-[16px] border-2 text-xs transition-all ${isCompleted
                      ? "border-ink bg-white text-ink shadow-sm"
                      : isCurrent
                        ? "border-ink bg-orchid text-ink font-bold shadow-card"
                        : "border-cream-border bg-[#FAF4EA] text-ink-muted"
                      }`}
                  >
                    {isCompleted ? (
                      <CheckCircle2 className="h-4 w-4 text-ink shrink-0" />
                    ) : isCurrent ? (
                      <Loader2 className="h-4 w-4 text-ink animate-spin shrink-0" />
                    ) : (
                      <div className="h-3.5 w-3.5 rounded-full border border-ink/40 shrink-0" />
                    )}
                    <div className="truncate">
                      <div className="truncate font-heading">{ag.label}</div>
                      <div className="text-[10px] text-ink-muted truncate">{ag.desc}</div>
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Real-time Streaming Event Log Console */}
            <div className="rounded-[18px] border-2 border-ink bg-ink p-4 font-mono text-[11px] space-y-1.5 max-h-48 overflow-y-auto text-cream">
              <div className="text-cream/50 pb-1 border-b border-cream/20 text-[10px] uppercase tracking-wider flex items-center justify-between">
                <span>Live Agent Execution Console</span>
                <span className="text-orchid">● SSE Streaming</span>
              </div>
              {logs.length === 0 ? (
                <div className="text-cream/40 italic">Connecting to autonomous agent stream...</div>
              ) : (
                logs.map((log, idx) => (
                  <div key={idx} className="text-cream/90 leading-relaxed">
                    <span className="text-orchid mr-2">&gt;</span>
                    {log}
                  </div>
                ))
              )}
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}

export default function NewResearchPage() {
  return (
    <Suspense fallback={<div className="py-24 text-center text-xs font-mono text-ink-muted">Loading research wizard...</div>}>
      <NewResearchContent />
    </Suspense>
  );
}
