import { useEffect, useMemo, useState } from "react";
import dayjs from "dayjs";
import relativeTime from "dayjs/plugin/relativeTime";

import { KanbanBoard, PIPELINE_STATUSES } from "./components/KanbanBoard";
import { DashboardSummary, StatusBreakdown } from "./components/DashboardSummary";
import { LeadDetails } from "./components/LeadDetails";
import { ReminderPanel } from "./components/ReminderPanel";
import {
  getDashboardMetrics,
  getLeadActivity,
  getLeadNotes,
  getLeadTimeline,
  getLeads,
  getTodayReminders,
} from "./services/api";
import type {
  Activity,
  DashboardMetrics,
  DMMessage,
  Lead,
  LeadStatus,
  Note,
  Reminder,
} from "./types";
import "./styles/app.css";

dayjs.extend(relativeTime);

export default function App() {
  const [dashboard, setDashboard] = useState<DashboardMetrics | null>(null);
  const [leads, setLeads] = useState<Lead[]>([]);
  const [selectedLead, setSelectedLead] = useState<Lead | null>(null);
  const [timeline, setTimeline] = useState<DMMessage[]>([]);
  const [notes, setNotes] = useState<Note[]>([]);
  const [activities, setActivities] = useState<Activity[]>([]);
  const [reminders, setReminders] = useState<Reminder[]>([]);
  const [statusFilter, setStatusFilter] = useState<LeadStatus | "all">("all");
  const [search, setSearch] = useState("");

  useEffect(() => {
    getDashboardMetrics().then(setDashboard);
    getLeads().then((data) => {
      setLeads(data);
      setSelectedLead((current) => current ?? data[0] ?? null);
    });
    getTodayReminders().then(setReminders);
  }, []);

  useEffect(() => {
    if (!selectedLead) {
      setTimeline([]);
      setNotes([]);
      setActivities([]);
      return;
    }
    getLeadTimeline(selectedLead.id).then(setTimeline);
    getLeadNotes(selectedLead.id).then(setNotes);
    getLeadActivity(selectedLead.id).then(setActivities);
  }, [selectedLead?.id]);

  const filteredLeads = useMemo(() => {
    return leads.filter((lead) => {
      const matchesStatus = statusFilter === "all" || lead.status === statusFilter;
      const query = search.trim().toLowerCase();
      const matchesQuery =
        !query ||
        lead.name.toLowerCase().includes(query) ||
        (lead.handle ?? "").toLowerCase().includes(query) ||
        (lead.snippet ?? "").toLowerCase().includes(query);
      return matchesStatus && matchesQuery;
    });
  }, [leads, statusFilter, search]);

  useEffect(() => {
    if (!filteredLeads.length) {
      setSelectedLead(null);
      return;
    }
    if (!selectedLead || !filteredLeads.some((lead) => lead.id === selectedLead.id)) {
      setSelectedLead(filteredLeads[0]);
    }
  }, [filteredLeads, selectedLead?.id]);

  const statusOptions = useMemo<Array<{ value: LeadStatus | "all"; label: string }>>(
    () => [{ value: "all", label: "All statuses" }, ...PIPELINE_STATUSES],
    []
  );

  return (
    <div className="app-shell">
      <DashboardSummary metrics={dashboard} />

      <div className="content-grid">
        <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
          <section className="panel">
            <div className="panel-header">
              <h3 className="panel-title">Filters</h3>
            </div>
            <div className="filter-group">
              <input
                placeholder="Search name, handle, or snippet"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
              />
              <select
                value={statusFilter}
                onChange={(event) => setStatusFilter(event.target.value as LeadStatus | "all")}
              >
                {statusOptions.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </div>
            <StatusBreakdown metrics={dashboard} />
          </section>

          <ReminderPanel
            reminders={reminders}
            leads={leads}
            onSelectLead={(leadId) => {
              const match = leads.find((lead) => lead.id === leadId);
              if (match) {
                setSelectedLead(match);
              }
            }}
          />
        </div>

        <KanbanBoard
          leads={filteredLeads}
          selectedLeadId={selectedLead?.id}
          onSelectLead={setSelectedLead}
        />

        <LeadDetails
          lead={selectedLead}
          timeline={timeline}
          notes={notes}
          activities={activities}
        />
      </div>
    </div>
  );
}
