import dayjs from "dayjs";

import type { Lead, LeadStatus } from "../types";

export const PIPELINE_STATUSES: Array<{ value: LeadStatus; label: string }> = [
  { value: "new", label: "New" },
  { value: "contacted", label: "Contacted" },
  { value: "follow_up", label: "Follow-Up" },
  { value: "won", label: "Won" },
  { value: "lost", label: "Lost" },
];

interface KanbanBoardProps {
  leads: Lead[];
  selectedLeadId?: number | null;
  onSelectLead: (lead: Lead) => void;
}

const STATUS_ACCENTS: Record<LeadStatus, string> = {
  new: "rgba(148, 163, 184, 0.65)",
  contacted: "#38bdf8",
  follow_up: "#f97316",
  won: "#22c55e",
  lost: "#ef4444",
};

export function KanbanBoard({ leads, selectedLeadId, onSelectLead }: KanbanBoardProps) {
  const grouped = PIPELINE_STATUSES.map((column) => ({
    ...column,
    leads: leads.filter((lead) => lead.status === column.value),
  }));

  return (
    <section className="panel" style={{ gridColumn: "span 1" }}>
      <div className="panel-header">
        <h3 className="panel-title">Pipeline</h3>
        <span style={{ color: "rgba(148, 163, 184, 0.8)", fontSize: "0.85rem" }}>
          {leads.length} leads
        </span>
      </div>
      <div className="kanban-board">
        {grouped.map((column) => (
          <div key={column.value} className="kanban-column">
            <div className="kanban-header">
              <span>{column.label}</span>
              <span style={{ fontSize: "0.85rem", color: "rgba(148, 163, 184, 0.75)" }}>
                {column.leads.length}
              </span>
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
              {column.leads.map((lead) => (
                <article
                  key={lead.id}
                  className={`lead-card ${selectedLeadId === lead.id ? "selected" : ""}`}
                  onClick={() => onSelectLead(lead)}
                >
                  <div className="lead-meta">
                    <span>@{lead.handle ?? "unknown"}</span>
                    <span>{dayjs(lead.last_message_at ?? lead.updated_at).fromNow()}</span>
                  </div>
                  <strong style={{ fontSize: "1.05rem" }}>{lead.name}</strong>
                  {lead.snippet && (
                    <p style={{ margin: 0, fontSize: "0.85rem", color: "rgba(226, 232, 240, 0.8)" }}>
                      “{lead.snippet}”
                    </p>
                  )}
                  <div style={{ display: "flex", flexWrap: "wrap", gap: "0.35rem" }}>
                    <span className="badge" style={{ backgroundColor: `${STATUS_ACCENTS[lead.status]}22`, color: STATUS_ACCENTS[lead.status] }}>
                      {column.label}
                    </span>
                    <span className="tag-pill">{lead.platform}</span>
                    {lead.tags.map((tag) => (
                      <span
                        key={tag.id}
                        className="tag-pill"
                        style={{ backgroundColor: tag.color ?? "rgba(148, 163, 184, 0.2)" }}
                      >
                        {tag.name}
                      </span>
                    ))}
                  </div>
                </article>
              ))}
              {!column.leads.length && (
                <p style={{ color: "rgba(148, 163, 184, 0.55)", fontSize: "0.8rem" }}>
                  Nothing in this stage yet.
                </p>
              )}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
