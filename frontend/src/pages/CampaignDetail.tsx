import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, type Approval, type Campaign } from "../api/client";

type Tab = "overview" | "program" | "validation" | "agents" | "approvals";

export default function CampaignDetail() {
  const { id } = useParams<{ id: string }>();
  const [campaign, setCampaign] = useState<Campaign | null>(null);
  const [approvals, setApprovals] = useState<Approval[]>([]);
  const [tab, setTab] = useState<Tab>("overview");
  const [agentLog, setAgentLog] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    if (!id) return;
    setLoading(true);
    try {
      const [c, a] = await Promise.all([
        api.getCampaign(id),
        api.listApprovals(id),
      ]);
      setCampaign(c);
      setApprovals(a);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Load failed");
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    load();
  }, [load]);

  const runAgents = async () => {
    if (!id) return;
    setRunning(true);
    setError(null);
    try {
      const result = await api.runAgents(id);
      setAgentLog(result.messages);
      await load();
      setTab("agents");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Agent run failed");
    } finally {
      setRunning(false);
    }
  };

  const decide = async (approvalId: string, status: "approved" | "rejected") => {
    await api.decideApproval(approvalId, status);
    await load();
  };

  if (loading) return <p style={{ color: "var(--muted)" }}>Loading campaign…</p>;
  if (!campaign) return <p>Campaign not found. <Link to="/">Back</Link></p>;

  const ob = campaign.ob_validation;

  return (
    <>
      <header className="page-header">
        <p style={{ margin: "0 0 0.5rem" }}>
          <Link to="/">← Dashboard</Link>
        </p>
        <h1>{campaign.order_brief.client_name || "Untitled campaign"}</h1>
        <p>
          SO {campaign.order_brief.so_number} ·{" "}
          <span className={`badge badge-${campaign.status}`}>
            {campaign.status.replace(/_/g, " ")}
          </span>
        </p>
      </header>

      {error && <div className="alert alert-danger">{error}</div>}

      {ob && !ob.is_complete && (
        <div className="alert alert-warning">
          <strong>RED FLAG:</strong> Missing mandatory fields: {ob.missing_fields.join(", ")}
        </div>
      )}

      <div className="actions" style={{ marginBottom: "1rem" }}>
        <button className="btn btn-primary" disabled={running} onClick={runAgents}>
          {running ? "Running LangGraph pipeline…" : "Run agent pipeline"}
        </button>
      </div>

      <div className="tabs">
        {(["overview", "program", "validation", "agents", "approvals"] as Tab[]).map((t) => (
          <button
            key={t}
            type="button"
            className={`tab ${tab === t ? "active" : ""}`}
            onClick={() => setTab(t)}
          >
            {t}
          </button>
        ))}
      </div>

      {tab === "overview" && (
        <div className="grid-2">
          <div className="card">
            <h3 style={{ marginTop: 0 }}>Order Brief</h3>
            <pre className="json-block">{JSON.stringify(campaign.order_brief, null, 2)}</pre>
          </div>
          <div className="card">
            <h3 style={{ marginTop: 0 }}>Structured brief</h3>
            <pre className="json-block">
              {JSON.stringify(campaign.structured_brief ?? { note: "Run agents to generate" }, null, 2)}
            </pre>
          </div>
        </div>
      )}

      {tab === "program" && (
        <div className="card">
          <h3 style={{ marginTop: 0 }}>Program design</h3>
          <pre className="json-block">
            {JSON.stringify(campaign.program_design ?? { note: "Not generated yet" }, null, 2)}
          </pre>
        </div>
      )}

      {tab === "validation" && (
        <div className="card">
          <h3 style={{ marginTop: 0 }}>Validation & risk</h3>
          {campaign.validation_result ? (
            <>
              <div
                className={`alert ${(campaign.validation_result as { passed?: boolean }).passed ? "alert-success" : "alert-danger"}`}
              >
                Health score: {(campaign.validation_result as { health_score?: number }).health_score}
                {" · "}
                {(campaign.validation_result as { passed?: boolean }).passed ? "PASSED" : "BLOCKED"}
              </div>
              <pre className="json-block">{JSON.stringify(campaign.validation_result, null, 2)}</pre>
            </>
          ) : (
            <p style={{ color: "var(--muted)" }}>Run agents to validate program.</p>
          )}
        </div>
      )}

      {tab === "agents" && (
        <div className="card">
          <h3 style={{ marginTop: 0 }}>LangGraph agent log</h3>
          <div className="agent-log">
            {agentLog.length
              ? agentLog.join("\n")
              : "No run in this session. Click “Run agent pipeline”."}
          </div>
        </div>
      )}

      {tab === "approvals" && (
        <div className="card">
          <h3 style={{ marginTop: 0 }}>Approvals</h3>
          {approvals.length === 0 ? (
            <p style={{ color: "var(--muted)" }}>No approvals yet.</p>
          ) : (
            <table className="table">
              <thead>
                <tr>
                  <th>Type</th>
                  <th>Status</th>
                  <th>Notes</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {approvals.map((a) => (
                  <tr key={a.id}>
                    <td>{a.approval_type.replace(/_/g, " ")}</td>
                    <td>{a.status}</td>
                    <td>{a.notes || "—"}</td>
                    <td>
                      {a.status === "pending" && (
                        <>
                          <button
                            type="button"
                            className="btn btn-ghost"
                            style={{ padding: "0.3rem 0.6rem", marginRight: 4 }}
                            onClick={() => decide(a.id, "approved")}
                          >
                            Approve
                          </button>
                          <button
                            type="button"
                            className="btn btn-ghost"
                            style={{ padding: "0.3rem 0.6rem" }}
                            onClick={() => decide(a.id, "rejected")}
                          >
                            Reject
                          </button>
                        </>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </>
  );
}
