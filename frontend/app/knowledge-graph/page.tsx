"use client";

import React, { useState, useEffect, useMemo } from "react";
import { AppShell } from "@/components/layout/AppShell";
import {
  ReactFlow,
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  Node,
  Edge,
  MarkerType,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { GitGraph, Filter, Download, Sparkles, Layers, Info } from "lucide-react";
import { api } from "@/lib/api";
import { useAppStore } from "@/lib/store";

export default function KnowledgeGraphPage() {
  const { activeProject } = useAppStore();
  const [selectedNode, setSelectedNode] = useState<any>(null);
  const [filterCategory, setFilterCategory] = useState("all");

  const [nodes, setNodes, onNodesChange] = useNodesState<Node>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<Edge>([]);

  useEffect(() => {
    async function loadGraphData() {
      let currentProj = activeProject;
      if (!currentProj) {
        const projs = await api.listProjects().catch(() => []);
        if (projs.length > 0) {
          currentProj = projs[0];
          useAppStore.getState().setActiveProject(projs[0]);
        }
      }
      if (!currentProj) return;

      const [papers, gaps, opps] = await Promise.all([
        api.listProjectPapers(currentProj.id).catch(() => []),
        api.getProjectGaps(currentProj.id).catch(() => []),
        api.listOpportunities(currentProj.id).catch(() => []),
      ]);

      const newNodes: Node[] = [];
      const newEdges: Edge[] = [];

      // 1. Central Project Root Node (Pill shape in Ink & Cream)
      newNodes.push({
        id: "project_root",
        data: {
          label: currentProj.title,
          category: "project",
          details: `Target Domain: ${currentProj.domain}`,
        },
        position: { x: 450, y: 50 },
        style: {
          background: "#191516",
          color: "#F5EBDD",
          border: "2px solid #191516",
          borderRadius: "9999px",
          padding: "12px 20px",
          fontWeight: 700,
          fontSize: "12px",
          width: 240,
          boxShadow: "0 4px 16px rgba(25, 21, 22, 0.15)",
        },
      });

      // 2. Paper Nodes (Clean white cards with Ink border)
      papers.slice(0, 6).forEach((p, idx) => {
        const nodeId = `paper_${p.id || idx}`;
        newNodes.push({
          id: nodeId,
          data: {
            label: p.title,
            category: "paper",
            details: `Venue: ${p.venue || "Journal"} (${p.publication_year || "N/A"})\nCitations: ${p.citation_count || 0}`,
          },
          position: { x: 100 + idx * 160, y: 220 + (idx % 2) * 50 },
          style: {
            background: "#FFFFFF",
            color: "#191516",
            border: "2px solid #191516",
            borderRadius: "16px",
            padding: "10px 12px",
            fontSize: "11px",
            fontWeight: 600,
            width: 170,
            boxShadow: "0 2px 8px rgba(25, 21, 22, 0.06)",
          },
        });

        // Edge from project to paper
        newEdges.push({
          id: `e_proj_${nodeId}`,
          source: "project_root",
          target: nodeId,
          label: "retrieved",
          style: { stroke: "#191516", strokeWidth: 1.5 },
          labelStyle: { fill: "#5C5154", fontSize: 9, fontFamily: "Plus Jakarta Sans" },
        });

        // 3. Methodology Nodes (Cream background)
        const method = p.analysis?.proposed_model || p.analysis?.research_methodology;
        if (method) {
          const methodId = `method_${idx}`;
          newNodes.push({
            id: methodId,
            data: { label: method, category: "methodology", details: "Architecture / Method" },
            position: { x: 80 + idx * 160, y: 390 },
            style: {
              background: "#FAF4EA",
              color: "#191516",
              border: "1.5px solid #191516",
              borderRadius: "12px",
              padding: "8px 10px",
              fontSize: "10px",
              width: 150,
            },
          });
          newEdges.push({
            id: `e_p_m_${nodeId}`,
            source: nodeId,
            target: methodId,
            label: "uses model",
            style: { stroke: "#E9A0C9", strokeWidth: 2 },
            labelStyle: { fill: "#191516", fontSize: 8 },
          });
        }
      });

      // 4. Research Gap Nodes (Orchid Pink background)
      gaps.slice(0, 3).forEach((g, idx) => {
        const gapId = `gap_${idx}`;
        newNodes.push({
          id: gapId,
          data: {
            label: g.title,
            category: "gap",
            details: `Class: ${g.category}\nImpact: ${g.research_impact}\nConfidence: ${Math.round(g.confidence_level * 100)}%`,
          },
          position: { x: 200 + idx * 260, y: 520 },
          style: {
            background: "#E9A0C9",
            color: "#191516",
            border: "2px solid #191516",
            borderRadius: "16px",
            padding: "12px",
            fontSize: "11px",
            fontWeight: 700,
            width: 220,
            boxShadow: "0 4px 12px rgba(233, 160, 201, 0.4)",
          },
        });
      });

      // 5. Research Opportunity Nodes (White card with Orchid Pink accent border)
      opps.slice(0, 3).forEach((o, idx) => {
        const oppId = `opp_${idx}`;
        newNodes.push({
          id: oppId,
          data: {
            label: o.title,
            category: "opportunity",
            details: `Tier: ${o.implementation_level}\nFeasibility: ${Math.round(o.overall_score * 100)}%`,
          },
          position: { x: 220 + idx * 260, y: 680 },
          style: {
            background: "#FFFFFF",
            color: "#191516",
            border: "2px solid #191516",
            borderRadius: "16px",
            padding: "12px",
            fontSize: "11px",
            fontWeight: 700,
            width: 220,
            boxShadow: "0 4px 16px rgba(25, 21, 22, 0.1)",
          },
        });

        // Edge from gap to opportunity
        newEdges.push({
          id: `e_gap_opp_${idx}`,
          source: `gap_${idx}`,
          target: oppId,
          label: "addresses gap",
          style: { stroke: "#191516", strokeWidth: 2 },
          labelStyle: { fill: "#191516", fontSize: 9, fontWeight: 700 },
          markerEnd: { type: MarkerType.ArrowClosed, color: "#191516" },
        });
      });

      setNodes(newNodes);
      setEdges(newEdges);
    }

    loadGraphData();
  }, [activeProject, setNodes, setEdges]);

  const onNodeClick = (_: any, node: Node) => {
    setSelectedNode(node);
  };

  const filteredNodes = useMemo(() => {
    if (filterCategory === "all") return nodes;
    return nodes.filter((n) => n.data?.category === filterCategory || n.data?.category === "project");
  }, [nodes, filterCategory]);

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Header Controls */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <span className="text-[11px] font-mono uppercase tracking-widest text-orchid-dark font-bold bg-orchid-light px-3 py-0.5 rounded-full border border-orchid">
              Ontological Network
            </span>
            <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-ink tracking-tight mt-1">
              Interactive Research Knowledge Graph
            </h1>
            <p className="text-xs text-ink-muted mt-1">
              Explore citation influence, methodology dependencies, and discovered research gap trajectories.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <select
              value={filterCategory}
              onChange={(e) => setFilterCategory(e.target.value)}
              className="rounded-full border-2 border-ink bg-white px-4 py-2 text-xs font-semibold text-ink focus:border-orchid focus:outline-none shadow-sm"
            >
              <option value="all">All Graph Nodes</option>
              <option value="paper">Academic Papers Only</option>
              <option value="methodology">Methodologies</option>
              <option value="gap">Research Gaps</option>
              <option value="opportunity">Opportunities</option>
            </select>
          </div>
        </div>

        {/* Visual Graph Container */}
        <div className="card-editorial bg-white rounded-[24px] border-2 border-ink shadow-float overflow-hidden h-[620px] relative">
          <ReactFlow
            nodes={filteredNodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onNodeClick={onNodeClick}
            fitView
          >
            <Background color="#191516" gap={24} size={1} style={{ opacity: 0.15 }} />
            <Controls className="!bg-white !border-2 !border-ink !rounded-xl !shadow-card !text-ink" />
            <MiniMap
              nodeStrokeColor="#191516"
              nodeColor={(n: any) => {
                if (n.data?.category === "gap") return "#E9A0C9";
                if (n.data?.category === "opportunity") return "#191516";
                return "#FAF4EA";
              }}
              className="!bg-white !border-2 !border-ink !rounded-xl"
            />
          </ReactFlow>

          {/* Selected Node Inspector Drawer */}
          {selectedNode && (
            <div className="absolute right-4 top-4 max-w-sm card-editorial bg-white p-5 rounded-[20px] border-2 border-ink shadow-float z-20 space-y-3">
              <div className="flex items-center justify-between pb-2 border-b border-cream-border">
                <span className="text-[10px] font-mono uppercase tracking-wider text-orchid-dark font-bold bg-orchid-light px-2.5 py-0.5 rounded-full border border-orchid">
                  {selectedNode.data?.category}
                </span>
                <button
                  onClick={() => setSelectedNode(null)}
                  className="w-5 h-5 rounded-full border border-ink text-ink flex items-center justify-center text-xs hover:bg-cream-surface"
                >
                  &times;
                </button>
              </div>

              <div>
                <h4 className="font-heading font-bold text-sm text-ink">
                  {selectedNode.data?.label}
                </h4>
                <p className="text-xs text-ink-muted mt-1 whitespace-pre-line leading-relaxed">
                  {selectedNode.data?.details}
                </p>
              </div>

              <div className="pt-2 border-t border-cream-border flex items-center justify-between text-[11px] font-mono text-ink-muted">
                <span>Node ID: {selectedNode.id}</span>
                <span className="text-orchid-dark font-bold">100% Provenance</span>
              </div>
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
}
