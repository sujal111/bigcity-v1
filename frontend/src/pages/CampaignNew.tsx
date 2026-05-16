import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, emptyOrderBrief } from "../api/client";
import OrderBriefForm from "../components/OrderBriefForm";

export default function CampaignNew() {
  const navigate = useNavigate();
  const [ob, setOb] = useState(emptyOrderBrief);
  const [rawInput, setRawInput] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const submit = async (runAgents: boolean) => {
    setSaving(true);
    setError(null);
    try {
      const campaign = await api.createCampaign(ob, rawInput || undefined);
      if (runAgents) {
        await api.runAgents(campaign.id);
      }
      navigate(`/campaigns/${campaign.id}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to save");
    } finally {
      setSaving(false);
    }
  };

  return (
    <>
      <header className="page-header">
        <h1>New Order Brief</h1>
        <p>Mandatory fields marked with * — incomplete OBs block program design</p>
      </header>

      {error && <div className="alert alert-danger">{error}</div>}

      <div className="card">
        <OrderBriefForm value={ob} onChange={setOb} />
        <div className="full" style={{ marginTop: "1rem" }}>
          <label>Raw input (email / transcript excerpt)</label>
          <textarea
            value={rawInput}
            onChange={(e) => setRawInput(e.target.value)}
            placeholder="Paste client brief, email, or call notes…"
          />
        </div>
        <div className="actions">
          <button type="button" className="btn btn-ghost" disabled={saving} onClick={() => submit(false)}>
            Save draft
          </button>
          <button type="button" className="btn btn-primary" disabled={saving} onClick={() => submit(true)}>
            {saving ? "Running…" : "Save & run agents"}
          </button>
        </div>
      </div>
    </>
  );
}
