import { useEffect, useState } from "react";
import { api, type KnowledgeChunk } from "../api/client";

export default function Knowledge() {
  const [chunks, setChunks] = useState<KnowledgeChunk[]>([]);
  const [q, setQ] = useState("");
  const [sector, setSector] = useState("FMCG");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api
      .listKnowledge(q || undefined, sector || undefined)
      .then(setChunks)
      .finally(() => setLoading(false));
  }, [q, sector]);

  return (
    <>
      <header className="page-header">
        <h1>Knowledge Base</h1>
        <p>BigCity KB — templates, playbooks, guardrails (in-memory seed)</p>
      </header>

      <div className="card" style={{ marginBottom: "1rem" }}>
        <div className="form-grid">
          <div>
            <label>Search</label>
            <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="cashback, code, finance…" />
          </div>
          <div>
            <label>Sector</label>
            <select value={sector} onChange={(e) => setSector(e.target.value)}>
              <option value="FMCG">FMCG</option>
              <option value="CD">CD</option>
              <option value="Banking">Banking</option>
            </select>
          </div>
        </div>
      </div>

      {loading ? (
        <p style={{ color: "var(--muted)" }}>Loading…</p>
      ) : (
        <div className="grid-2">
          {chunks.map((k) => (
            <article key={k.id} className="card">
              <div style={{ display: "flex", gap: "0.5rem", marginBottom: "0.5rem", flexWrap: "wrap" }}>
                <span className="badge badge-structured">{k.layer}</span>
                <span className="mono" style={{ color: "var(--muted)", fontSize: "0.75rem" }}>
                  {k.sector}
                </span>
              </div>
              <h3 style={{ margin: "0 0 0.5rem", fontSize: "1rem" }}>{k.title}</h3>
              <p style={{ margin: 0, color: "var(--muted)", fontSize: "0.9rem" }}>{k.content}</p>
              {k.tags.length > 0 && (
                <p className="mono" style={{ marginTop: "0.75rem", fontSize: "0.7rem", color: "var(--accent)" }}>
                  {k.tags.join(" · ")}
                </p>
              )}
            </article>
          ))}
        </div>
      )}
    </>
  );
}
