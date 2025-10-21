import dayjs from "dayjs";

import type { Lead, Reminder } from "../types";

interface ReminderPanelProps {
  reminders: Reminder[];
  leads: Lead[];
  onSelectLead?: (leadId: number) => void;
}

export function ReminderPanel({ reminders, leads, onSelectLead }: ReminderPanelProps) {
  const lookupLead = (leadId: number) => leads.find((lead) => lead.id === leadId);

  if (!reminders.length) {
    return (
      <div className="panel">
        <div className="panel-header">
          <h3 className="panel-title">Today's nudges</h3>
        </div>
        <p style={{ color: "rgba(148, 163, 184, 0.7)" }}>No reminders due today. You're all caught up!</p>
      </div>
    );
  }

  return (
    <div className="panel">
      <div className="panel-header">
        <h3 className="panel-title">Today's nudges</h3>
        <span className="badge" style={{ backgroundColor: "rgba(96, 165, 250, 0.2)", color: "#60a5fa" }}>
          {reminders.length}
        </span>
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
        {reminders.map((reminder) => {
          const lead = lookupLead(reminder.lead_id);
          const isPast = dayjs(reminder.remind_at).isBefore(dayjs());

          return (
            <article
              key={reminder.id}
              className={`reminder-item ${reminder.is_done ? "reminder-done" : ""}`}
              onClick={() => onSelectLead?.(reminder.lead_id)}
            >
              <div className="reminder-time">
                <span>{dayjs(reminder.remind_at).format("HH:mm")}</span>
                {isPast && !reminder.is_done && <span style={{ color: "#f97316" }}>Overdue</span>}
                {reminder.is_done && <span style={{ color: "#22c55e" }}>Done</span>}
              </div>
              <strong>{reminder.message ?? "Follow up"}</strong>
              {lead && (
                <span style={{ fontSize: "0.8rem", color: "rgba(148, 163, 184, 0.8)" }}>
                  {lead.name} · {lead.platform}
                </span>
              )}
            </article>
          );
        })}
      </div>
    </div>
  );
}
