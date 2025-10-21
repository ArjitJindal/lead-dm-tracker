import dayjs from "dayjs";

import type { Activity, DMMessage, Lead, Note } from "../types";

interface LeadDetailsProps {
  lead: Lead | null;
  timeline: DMMessage[];
  notes: Note[];
  activities: Activity[];
}

const DIRECTION_LABELS: Record<string, string> = {
  inbound: "Inbound",
  outbound: "Outbound",
};

export function LeadDetails({ lead, timeline, notes, activities }: LeadDetailsProps) {
  if (!lead) {
    return (
      <section className="panel">
        <h3 className="panel-title">Lead details</h3>
        <p style={{ color: "rgba(148, 163, 184, 0.7)" }}>Select a lead to preview their DM timeline and notes.</p>
      </section>
    );
  }

  return (
    <section className="panel lead-detail">
      <div className="lead-header">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <h3 style={{ margin: 0 }}>{lead.name}</h3>
            <p style={{ margin: 0, color: "rgba(148, 163, 184, 0.75)" }}>@{lead.handle ?? "unknown"}</p>
          </div>
          <span className="badge" style={{ backgroundColor: "rgba(129, 140, 248, 0.25)", color: "#818cf8" }}>
            {lead.status.replace("_", " ")}
          </span>
        </div>
        {lead.headline && <p style={{ margin: 0, color: "rgba(226, 232, 240, 0.85)" }}>{lead.headline}</p>}
        {lead.location && (
          <span style={{ color: "rgba(148, 163, 184, 0.8)", fontSize: "0.85rem" }}>{lead.location}</span>
        )}
      </div>

      <div>
        <h4 style={{ margin: "0 0 0.5rem 0" }}>DM Timeline</h4>
        <div className="timeline">
          {timeline.map((message) => (
            <article key={message.id} className={`timeline-item ${message.direction}`}>
              <div className="lead-meta">
                <strong>{DIRECTION_LABELS[message.direction] ?? message.direction}</strong>
                <span>{dayjs(message.sent_at).format("MMM D, HH:mm")}</span>
              </div>
              <p style={{ margin: 0 }}>{message.body}</p>
            </article>
          ))}
          {!timeline.length && (
            <p style={{ color: "rgba(148, 163, 184, 0.65)" }}>No messages yet for this lead.</p>
          )}
        </div>
      </div>

      <div>
        <h4 style={{ margin: "0 0 0.5rem 0" }}>Notes</h4>
        <div className="note-list">
          {notes.map((note) => (
            <article key={note.id} className="note-card">
              <div className="lead-meta">
                <span>{dayjs(note.created_at).format("MMM D, HH:mm")}</span>
              </div>
              <p style={{ margin: 0 }}>{note.content}</p>
            </article>
          ))}
          {!notes.length && <p style={{ color: "rgba(148, 163, 184, 0.65)" }}>No notes yet.</p>}
        </div>
      </div>

      <div>
        <h4 style={{ margin: "0 0 0.5rem 0" }}>Recent activity</h4>
        <div className="activity-feed">
          {activities.map((activity) => (
            <article key={activity.id} className="activity-item">
              <div className="lead-meta">
                <span style={{ textTransform: "uppercase", fontWeight: 600 }}>{activity.type.replace("_", " ")}</span>
                <span>{dayjs(activity.created_at).fromNow()}</span>
              </div>
              <p style={{ margin: 0 }}>{activity.description}</p>
              {activity.metadata && (
                <small style={{ color: "rgba(148, 163, 184, 0.75)" }}>{activity.metadata}</small>
              )}
            </article>
          ))}
          {!activities.length && <p style={{ color: "rgba(148, 163, 184, 0.65)" }}>No activity captured yet.</p>}
        </div>
      </div>
    </section>
  );
}
