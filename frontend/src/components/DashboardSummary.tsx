import dayjs from "dayjs";

import type { DashboardMetrics } from "../types";

interface DashboardSummaryProps {
  metrics: DashboardMetrics | null;
}

const STATUS_LABELS: Record<string, string> = {
  new: "New",
  contacted: "Contacted",
  follow_up: "Follow-Up",
  won: "Won",
  lost: "Lost",
};

const STATUS_COLORS: Record<string, string> = {
  new: "#94a3b8",
  contacted: "#38bdf8",
  follow_up: "#f97316",
  won: "#22c55e",
  lost: "#ef4444",
};

const PLATFORM_LABELS: Record<string, string> = {
  twitter: "Twitter",
  linkedin: "LinkedIn",
  manual: "Manual",
};

export function DashboardSummary({ metrics }: DashboardSummaryProps) {
  const formattedSync = metrics?.last_sync_at
    ? dayjs(metrics.last_sync_at).fromNow()
    : "No sync yet";

  return (
    <header className="app-header">
      <div>
        <h1>Lead DM Tracker</h1>
        <p style={{ margin: 0, color: "rgba(148, 163, 184, 0.8)" }}>
          Unified inbox for indie founders to nurture DM-driven deals.
        </p>
      </div>
      <div className="summary-grid">
        <div className="metric-card">
          <span className="metric-title">Total Leads</span>
          <span className="metric-value">{metrics?.total_leads ?? 0}</span>
          <small style={{ color: "rgba(148, 163, 184, 0.7)" }}>
            {metrics ? "Active across all channels" : "Sample data"}
          </small>
        </div>
        <div className="metric-card">
          <span className="metric-title">Reminders Today</span>
          <span className="metric-value">{metrics?.reminders_due_today ?? 0}</span>
          <small style={{ color: "rgba(148, 163, 184, 0.7)" }}>
            Nudges waiting for you
          </small>
        </div>
        <div className="metric-card">
          <span className="metric-title">Last Sync</span>
          <span className="metric-value" style={{ fontSize: "1.2rem" }}>
            {formattedSync}
          </span>
          <small style={{ color: "rgba(148, 163, 184, 0.7)" }}>
            Auto refresh every few minutes
          </small>
        </div>
      </div>
    </header>
  );
}

export function StatusBreakdown({ metrics }: DashboardSummaryProps) {
  if (!metrics) {
    return null;
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "0.5rem" }}>
      {metrics.status_breakdown.map((item) => (
        <div key={item.status} style={{ display: "flex", alignItems: "center", gap: "0.75rem" }}>
          <span
            className="badge"
            style={{
              backgroundColor: `${STATUS_COLORS[item.status]}22`,
              color: STATUS_COLORS[item.status],
            }}
          >
            {STATUS_LABELS[item.status]}
          </span>
          <strong style={{ fontSize: "1.1rem" }}>{item.count}</strong>
        </div>
      ))}
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          gap: "0.5rem",
          marginTop: "0.5rem",
        }}
      >
        {metrics.platform_breakdown.map((item) => (
          <span key={item.platform} className="tag-pill">
            {PLATFORM_LABELS[item.platform]} · {item.count}
          </span>
        ))}
      </div>
    </div>
  );
}
