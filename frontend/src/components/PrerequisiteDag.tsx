"use client";

import { useMemo } from "react";
import type { GraphNode, GraphSnapshot, PrerequisiteEdge } from "@/lib/types";

interface PrerequisiteDagProps {
  graph: GraphSnapshot;
  selectedId: string | null;
  onSelect: (node: GraphNode) => void;
}

interface PositionedNode extends GraphNode {
  x: number;
  y: number;
}

const NODE_W = 190;
const NODE_H = 66;

export function PrerequisiteDag({
  graph,
  selectedId,
  onSelect,
}: PrerequisiteDagProps) {
  const layout = useMemo(() => {
    const byDepth = new Map<number, GraphNode[]>();
    let maxDepth = 0;
    for (const node of graph.nodes) {
      maxDepth = Math.max(maxDepth, node.depth);
      const list = byDepth.get(node.depth) || [];
      list.push(node);
      byDepth.set(node.depth, list);
    }

    const colGap = 245;
    const rowGap = 92;
    const maxRows = Math.max(
      1,
      ...Array.from(byDepth.values()).map((items) => items.length)
    );
    const width = Math.max(760, (maxDepth + 1) * colGap + 80);
    const height = Math.max(420, maxRows * rowGap + 60);

    const positioned = new Map<string, PositionedNode>();
    for (const [depth, nodes] of byDepth.entries()) {
      const sorted = [...nodes].sort((a, b) => a.name.localeCompare(b.name));
      const totalH = sorted.length * rowGap;
      const startY = Math.max(30, (height - totalH) / 2);
      sorted.forEach((n, idx) => {
        positioned.set(n.id, {
          ...n,
          x: 40 + depth * colGap,
          y: startY + idx * rowGap,
        });
      });
    }
    return { positioned, width, height };
  }, [graph]);

  const connectedEdges = useMemo(() => {
    if (!selectedId) return new Set<string>();
    const set = new Set<string>();
    graph.edges.forEach((e) => {
      if (e.source_skill_id === selectedId || e.target_skill_id === selectedId) {
        set.add(`${e.source_skill_id}->${e.target_skill_id}`);
      }
    });
    return set;
  }, [graph.edges, selectedId]);

  const renderEdge = (edge: PrerequisiteEdge) => {
    const src = layout.positioned.get(edge.source_skill_id);
    const tgt = layout.positioned.get(edge.target_skill_id);
    if (!src || !tgt) return null;

    const x1 = src.x + NODE_W;
    const y1 = src.y + NODE_H / 2;
    const x2 = tgt.x;
    const y2 = tgt.y + NODE_H / 2;
    const mx = (x1 + x2) / 2;
    const key = `${edge.source_skill_id}->${edge.target_skill_id}`;
    const highlighted = connectedEdges.has(key);

    return (
      <path
        key={key}
        d={`M ${x1} ${y1} C ${mx} ${y1}, ${mx} ${y2}, ${x2} ${y2}`}
        fill="none"
        stroke={highlighted ? "#0d9488" : "#cbd5e1"}
        strokeWidth={highlighted ? 2.6 : 1.5}
        markerEnd={highlighted ? "url(#arrow-active)" : "url(#arrow-default)"}
      />
    );
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-xs">
      <div className="px-4 py-3 border-b border-slate-200 flex flex-wrap items-center justify-between gap-3 bg-slate-50">
        <div className="flex items-center gap-4 text-xs font-medium text-slate-600">
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-teal-500" /> Verified
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-amber-500" /> Self-Reported
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-slate-300" /> Unstarted
          </span>
        </div>
        <span className="text-xs text-slate-500">
          Click any competency node to inspect dependencies
        </span>
      </div>

      <div className="overflow-x-auto p-3">
        <svg
          role="img"
          aria-label="Interactive skill prerequisite directed acyclic graph"
          width={layout.width}
          height={layout.height}
          className="block"
        >
          <defs>
            <marker id="arrow-default" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
              <path d="M0,1 L7,4 L0,7 Z" fill="#94a3b8" />
            </marker>
            <marker id="arrow-active" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
              <path d="M0,1 L7,4 L0,7 Z" fill="#0d9488" />
            </marker>
          </defs>

          {graph.edges.map(renderEdge)}

          {Array.from(layout.positioned.values()).map((node) => {
            const isSelected = node.id === selectedId;
            const statusColor = node.verified
              ? "#0d9488"
              : node.learner_level > 0
              ? "#d97706"
              : "#94a3b8";

            return (
              <g
                key={node.id}
                transform={`translate(${node.x}, ${node.y})`}
                onClick={() => onSelect(node)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    onSelect(node);
                  }
                }}
                tabIndex={0}
                role="button"
                aria-label={`${node.name}, level ${node.learner_level}`}
                className="cursor-pointer focus:outline-none"
              >
                <rect
                  width={NODE_W}
                  height={NODE_H}
                  rx={10}
                  fill={isSelected ? "#f0fdfa" : "#ffffff"}
                  stroke={isSelected ? "#0d9488" : "#cbd5e1"}
                  strokeWidth={isSelected ? 2.4 : 1.2}
                />
                <rect width={6} height={NODE_H} rx={3} fill={statusColor} />
                <text
                  x={16}
                  y={24}
                  fontSize="12"
                  fontWeight="700"
                  fill="#0f172a"
                >
                  {node.name.length > 22
                    ? `${node.name.slice(0, 21)}…`
                    : node.name}
                </text>
                <text x={16} y={42} fontSize="11" fill="#475569">
                  {node.category} · L{node.difficulty_level}
                </text>
                <text x={16} y={56} fontSize="10" fill={statusColor} fontWeight="600">
                  {node.verified
                    ? `Verified L${node.learner_level}`
                    : node.learner_level > 0
                    ? `Self L${node.learner_level}`
                    : `${node.estimated_hours}h est.`}
                </text>
              </g>
            );
          })}
        </svg>
      </div>
    </div>
  );
}
