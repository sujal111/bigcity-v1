import type { OrderBrief } from "../api/client";

const MANDATORY: (keyof OrderBrief)[] = [
  "client_name",
  "industry_sector",
  "so_number",
  "so_copy",
  "campaign_type",
  "campaign_duration",
  "sub_type_pop",
  "assets_to_deliver",
  "campaign_rules_guardrails",
  "go_live_date",
  "important_points",
];

const LABELS: Record<keyof OrderBrief, string> = {
  client_name: "Client Name",
  industry_sector: "Industry / Sector",
  so_number: "SO Number",
  so_copy: "SO Copy",
  campaign_type: "Campaign Type / Template",
  campaign_duration: "Campaign Duration",
  sub_type_pop: "Sub-Type (Proof of Purchase)",
  assets_to_deliver: "Campaign Assets to Deliver",
  campaign_rules_guardrails: "Rules & Guardrails",
  go_live_date: "Go-Live Date",
  important_points: "Important Points",
  delivery_mechanic: "Delivery Mechanic",
  tech_type: "Tech Type",
  reward_type: "Reward Type",
  cap_limits: "Cap Limits",
};

type Props = {
  value: OrderBrief;
  onChange: (ob: OrderBrief) => void;
};

export default function OrderBriefForm({ value, onChange }: Props) {
  const set = (key: keyof OrderBrief, v: string) =>
    onChange({ ...value, [key]: v });

  const fields: (keyof OrderBrief)[] = [
    "client_name",
    "industry_sector",
    "so_number",
    "so_copy",
    "campaign_type",
    "campaign_duration",
    "sub_type_pop",
    "delivery_mechanic",
    "tech_type",
    "reward_type",
    "cap_limits",
    "assets_to_deliver",
    "campaign_rules_guardrails",
    "go_live_date",
    "important_points",
  ];

  return (
    <div className="form-grid">
      {fields.map((key) => (
        <div key={key} className={key.includes("points") || key.includes("assets") || key.includes("guardrails") ? "full" : ""}>
          <label>
            {LABELS[key]}
            {MANDATORY.includes(key) && <span className="req"> *</span>}
          </label>
          {key.includes("points") || key.includes("guardrails") || key.includes("assets") ? (
            <textarea
              value={value[key] ?? ""}
              onChange={(e) => set(key, e.target.value)}
            />
          ) : key === "industry_sector" ? (
            <select value={value[key] ?? ""} onChange={(e) => set(key, e.target.value)}>
              <option value="FMCG">FMCG</option>
              <option value="CD">CD</option>
              <option value="Banking">Banking</option>
            </select>
          ) : key === "tech_type" ? (
            <select value={value[key] ?? ""} onChange={(e) => set(key, e.target.value)}>
              <option value="Microsite">Microsite</option>
              <option value="WhatsApp">WhatsApp</option>
              <option value="Microsite + WhatsApp">Microsite + WhatsApp</option>
            </select>
          ) : (
            <input
              value={value[key] ?? ""}
              onChange={(e) => set(key, e.target.value)}
            />
          )}
        </div>
      ))}
    </div>
  );
}
