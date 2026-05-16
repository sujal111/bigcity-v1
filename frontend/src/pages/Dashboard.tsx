import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, type Campaign } from "../api/client";

export default function Dashboard() {
  const [campaigns, setCampaigns] = useState<Campaign[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .listCampaigns()
      .then(setCampaigns)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  return (
    <>
      <header className="page-header">
        <h1>Dashboard</h1>
        <p>Campaigns, agent runs, and approval queue</p>
      </header>

      {error && <div className="alert alert-danger">{error}</div>}

      <div className="card">
        <div className="actions" style={{ marginTop: 0, marginBottom: "1rem" }}>
          <Link to="/campaigns/new" className="btn btn-primary">
            + New Order Brief
          </Link>
        </div>
        {loading ? (
          <p style={{ color: "var(--muted)" }}>Loading…</p>
        ) : campaigns.length === 0 ? (
          <p style={{ color: "var(--muted)" }}>
            No campaigns yet. Create an Order Brief to start the agent pipeline.
          </p>
        ) : (
          <table className="table">
            <thead>
              <tr>
                <th>Client</th>
                <th>SO</th>
                <th>Type</th>
                <th>Status</th>
                <th>OB</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {campaigns.map((c) => (
                <tr key={c.id}>
                  <td>{c.order_brief.client_name || "—"}</td>
                  <td className="mono">{c.order_brief.so_number || "—"}</td>
                  <td>{c.order_brief.campaign_type || "—"}</td>
                  <td>
                    <span className={`badge badge-${c.status}`}>{c.status.replace(/_/g, " ")}</span>
                  </td>
                  <td>
                    {c.ob_validation?.is_complete ? (
                      <span style={{ color: "var(--success)" }}>Complete</span>
                    ) : (
                      <span style={{ color: "var(--warning)" }}>Incomplete</span>
                    )}
                  </td>
                  <td>
                    <Link to={`/campaigns/${c.id}`}>Open →</Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </>
  );
}
