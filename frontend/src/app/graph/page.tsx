"use client";

import { useCallback, useEffect, useMemo, useState, type FormEvent } from "react";
import { PrerequisiteDag } from "@/components/PrerequisiteDag";
import { apiFetch, ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import type { GraphNode, GraphSnapshot } from "@/lib/types";

export default function GraphPage() {
  const { user, token } = useAuth();
  const [graph, setGraph] = useState<GraphSnapshot>({ nodes: [], edges: [] });
  const [selected, setSelected] = useState<GraphNode | null>(null);
  const [srcId, setSrcId] = useState("");
  const [tgtId, setTgtId] = useState("");
  const [reqLevel, setReqLevel] = useState(3);
  const [rationale, setRationale] = useState("Foundational dependency");
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  const loadGraph = useCallback(() => {
    apiFetch<GraphSnapshot>("/graph", {}, token).then((data) => {
      setGraph(data);
      if (data.nodes.length >= 2) {
        setSrcId((prev) => prev || data.nodes[0].id);
        setTgtId((prev) => prev || data.nodes[1].id);
      }
    });
  }, [token]);

  useEffect(() => {
    loadGraph();
  }, [loadGraph]);

  const nodeNames = useMemo(
    () => new Map(graph.nodes.map((n) => [n.id, n.name])),
    [graph.nodes]
  );

  const selectedRelations = useMemo(() => {
    if (!selected) return { prereqs: [], unlocks: [] };
    return {
      prereqs: graph.edges.filter((e) => e.target_skill_id === selected.id),
      unlocks: graph.edges.filter((e) => e.source_skill_id === selected.id),
    };
  }, [graph.edges, selected]);

  const canEdit = user && (user.role === "admin" || user.role === "assessor");

  async function handleAddEdge(e: FormEvent) {
    e.preventDefault();
    if (!token) return;
    setError(null);
    setMessage(null);
    try {
      await apiFetch(
        "/graph/prerequisites",
        {
          method: "POST",
          body: JSON.stringify({
            source_skill_id: srcId,
            target_skill_id: tgtId,
            required_level: Number(reqLevel),
            rationale: rationale.trim(),
          }),
        },
        token
      );
      setMessage("Prerequisite edge added to Neo4j DAG.");
      loadGraph();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to add prerequisite edge.");
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Prerequisite Competency DAG</h1>
        <p className="text-sm text-slate-600">
          Directed acyclic dependency graph synchronized with Neo4j. Cycles are strictly rejected.
        </p>
      </div>

      <PrerequisiteDag
        graph={graph}
        selectedId={selected?.id ?? null}
        onSelect={setSelected}
      />

      {selected && (
        <section className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <p className="text-xs font-semibold uppercase text-teal-700">{selected.domain}</p>
            <h2 className="text-lg font-bold text-slate-900 mt-0.5">{selected.name}</h2>
            <p className="text-xs text-slate-500 mt-1">
              Difficulty L{selected.difficulty_level} · {selected.estimated_hours}h · Topological depth {selected.depth}
            </p>
          </div>
          <div>
            <h3 className="text-xs font-bold uppercase text-slate-500 mb-1.5">Requires Prerequisites</h3>
            {selectedRelations.prereqs.length === 0 ? (
              <p className="text-xs text-slate-500">Root competency (no prerequisites)</p>
            ) : (
              <ul className="space-y-1 text-xs text-slate-700">
                {selectedRelations.prereqs.map((e) => (
                  <li key={e.source_skill_id}>
                    <strong>{nodeNames.get(e.source_skill_id)}</strong> (L{e.required_level}+) — {e.rationale}
                  </li>
                ))}
              </ul>
            )}
          </div>
          <div>
            <h3 className="text-xs font-bold uppercase text-slate-500 mb-1.5">Unlocks Downstream</h3>
            {selectedRelations.unlocks.length === 0 ? (
              <p className="text-xs text-slate-500">Capstone skill</p>
            ) : (
              <ul className="space-y-1 text-xs text-slate-700">
                {selectedRelations.unlocks.map((e) => (
                  <li key={e.target_skill_id}>
                    <strong>{nodeNames.get(e.target_skill_id)}</strong> — {e.rationale}
                  </li>
                ))}
              </ul>
            )}
          </div>
        </section>
      )}

      {canEdit && (
        <form
          onSubmit={handleAddEdge}
          className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-4"
        >
          <h2 className="text-base font-bold text-slate-900">Add Prerequisite Edge (Cycle-Checked)</h2>
          {error && (
            <div role="alert" className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-sm text-rose-800">
              {error}
            </div>
          )}
          {message && (
            <div className="p-3 rounded-lg bg-teal-50 border border-teal-200 text-sm text-teal-800">
              {message}
            </div>
          )}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
            <label className="block text-xs font-medium text-slate-700">
              Prerequisite Skill
              <select
                value={srcId}
                onChange={(e) => setSrcId(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white"
              >
                {graph.nodes.map((n) => (
                  <option key={n.id} value={n.id}>{n.name}</option>
                ))}
              </select>
            </label>
            <label className="block text-xs font-medium text-slate-700">
              Target Skill
              <select
                value={tgtId}
                onChange={(e) => setTgtId(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white"
              >
                {graph.nodes.map((n) => (
                  <option key={n.id} value={n.id}>{n.name}</option>
                ))}
              </select>
            </label>
            <label className="block text-xs font-medium text-slate-700">
              Required Level
              <input type="number" min={1} max={5} value={reqLevel} onChange={(e) => setReqLevel(Number(e.target.value))} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
            </label>
            <label className="block text-xs font-medium text-slate-700">
              Rationale
              <input value={rationale} onChange={(e) => setRationale(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
            </label>
          </div>
          <button
            type="submit"
            className="px-4 py-2 rounded-lg bg-teal-600 hover:bg-teal-500 text-white text-sm font-semibold"
          >
            Link Prerequisite
          </button>
        </form>
      )}
    </div>
  );
}
