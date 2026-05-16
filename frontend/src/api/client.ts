const API = "/api";

export type OrderBrief = {
  client_name: string;
  industry_sector: string;
  so_number: string;
  so_copy: string;
  campaign_type: string;
  campaign_duration: string;
  sub_type_pop: string;
  assets_to_deliver: string;
  campaign_rules_guardrails: string;
  go_live_date: string;
  important_points: string;
  delivery_mechanic?: string;
  tech_type?: string;
  reward_type?: string;
  cap_limits?: string;
};

export type Campaign = {
  id: string;
  status: string;
  order_brief: OrderBrief;
  ob_validation?: {
    is_complete: boolean;
    missing_fields: string[];
    red_flags: string[];
  };
  structured_brief?: Record<string, unknown>;
  program_design?: Record<string, unknown>;
  validation_result?: Record<string, unknown>;
  agent_run_id?: string;
  created_at: string;
  updated_at: string;
};

export type Approval = {
  id: string;
  campaign_id: string;
  approval_type: string;
  status: string;
  notes: string;
  decided_by: string | null;
  created_at: string;
  updated_at: string;
};

export type KnowledgeChunk = {
  id: string;
  layer: string;
  sector: string;
  title: string;
  content: string;
  tags: string[];
  created_at: string;
};

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API}${path}`, {
    headers: { "Content-Type": "application/json", ...options?.headers },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || res.statusText);
  }
  return res.json();
}

export const api = {
  health: () => request<{ status: string }>("/health"),
  listCampaigns: () => request<Campaign[]>("/campaigns"),
  getCampaign: (id: string) => request<Campaign>(`/campaigns/${id}`),
  createCampaign: (order_brief: OrderBrief, raw_input?: string) =>
    request<Campaign>("/campaigns", {
      method: "POST",
      body: JSON.stringify({ order_brief, raw_input }),
    }),
  runAgents: (campaign_id: string) =>
    request<{ run_id: string; messages: string[]; state: Record<string, unknown> }>(
      "/agents/run",
      { method: "POST", body: JSON.stringify({ campaign_id }) }
    ),
  listApprovals: (campaign_id?: string) =>
    request<Approval[]>(
      `/approvals${campaign_id ? `?campaign_id=${campaign_id}` : ""}`
    ),
  decideApproval: (id: string, status: "approved" | "rejected", notes = "") =>
    request<Approval>(`/approvals/${id}/decide`, {
      method: "POST",
      body: JSON.stringify({ status, notes, decided_by: "dashboard_user" }),
    }),
  listKnowledge: (q?: string, sector?: string) => {
    const params = new URLSearchParams();
    if (q) params.set("q", q);
    if (sector) params.set("sector", sector);
    const qs = params.toString();
    return request<KnowledgeChunk[]>(`/knowledge${qs ? `?${qs}` : ""}`);
  },
};

export const emptyOrderBrief = (): OrderBrief => ({
  client_name: "",
  industry_sector: "FMCG",
  so_number: "",
  so_copy: "",
  campaign_type: "Assured Cashback",
  campaign_duration: "",
  sub_type_pop: "",
  assets_to_deliver: "",
  campaign_rules_guardrails: "",
  go_live_date: "",
  important_points: "",
  delivery_mechanic: "",
  tech_type: "Microsite",
  reward_type: "Cashback",
  cap_limits: "",
});
