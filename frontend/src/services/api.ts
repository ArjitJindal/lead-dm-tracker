import dayjs from "dayjs";

import type {
  Activity,
  DashboardMetrics,
  DMMessage,
  Lead,
  Note,
  Reminder,
} from "../types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api";

const now = dayjs();

const sampleLead: Lead = {
  id: 1,
  name: "Alex Indie",
  handle: "alexindie",
  platform: "twitter",
  status: "contacted",
  headline: "Founder @MicroSaaS",
  location: "Berlin, DE",
  snippet: "Loved your product update!",
  last_message_at: now.subtract(2, "day").toISOString(),
  created_at: now.subtract(10, "day").toISOString(),
  updated_at: now.subtract(1, "day").toISOString(),
  tags: [
    { id: 1, name: "warm", color: "#38bdf8", type: "preset" },
    { id: 2, name: "twitter", color: "#0ea5e9", type: "custom" },
  ],
};

const placeholderLeads: Lead[] = [
  sampleLead,
  {
    id: 2,
    name: "Casey Creator",
    handle: "casey_creator",
    platform: "linkedin",
    status: "follow_up",
    headline: "Marketing Consultant",
    location: "Austin, TX",
    snippet: "Send pricing details",
    last_message_at: now.subtract(5, "hour").toISOString(),
    created_at: now.subtract(6, "day").toISOString(),
    updated_at: now.subtract(3, "hour").toISOString(),
    tags: [{ id: 3, name: "follow-up", color: "#f97316", type: "preset" }],
  },
];

const placeholderTimeline: DMMessage[] = [
  {
    id: 101,
    lead_id: sampleLead.id,
    sender: "alexindie",
    body: "Hey! Could we jump on a call to talk about your async DM tracker?",
    sent_at: now.subtract(3, "day").toISOString(),
    direction: "inbound",
    external_id: null,
    created_at: now.subtract(3, "day").toISOString(),
    updated_at: now.subtract(3, "day").toISOString(),
  },
  {
    id: 102,
    lead_id: sampleLead.id,
    sender: "you",
    body: "Absolutely! Here's my Calendly link for this week.",
    sent_at: now.subtract(2, "day").toISOString(),
    direction: "outbound",
    external_id: null,
    created_at: now.subtract(2, "day").toISOString(),
    updated_at: now.subtract(2, "day").toISOString(),
  },
];

const placeholderActivities: Activity[] = [
  {
    id: 501,
    lead_id: sampleLead.id,
    type: "dm_received",
    description: "Alex Indie sent a DM",
    metadata: "Could we jump on a call...",
    created_at: now.subtract(3, "day").toISOString(),
    updated_at: now.subtract(3, "day").toISOString(),
  },
  {
    id: 502,
    lead_id: sampleLead.id,
    type: "note_added",
    description: "Call scheduled for Tuesday",
    metadata: null,
    created_at: now.subtract(2, "day").toISOString(),
    updated_at: now.subtract(2, "day").toISOString(),
  },
];

const placeholderNotes: Note[] = [
  {
    id: 201,
    lead_id: sampleLead.id,
    content: "Discovery call at 10am CET. Interested in white-label offering.",
    created_at: now.subtract(2, "day").toISOString(),
    updated_at: now.subtract(2, "day").toISOString(),
  },
];

const placeholderReminders: Reminder[] = [
  {
    id: 301,
    lead_id: sampleLead.id,
    remind_at: now.add(1, "day").hour(14).minute(0).second(0).toISOString(),
    message: "Send follow-up deck to Alex",
    notification_channel: "email",
    is_done: false,
    created_at: now.subtract(1, "day").toISOString(),
    updated_at: now.subtract(1, "day").toISOString(),
  },
];

const placeholderDashboard: DashboardMetrics = {
  total_leads: placeholderLeads.length,
  status_breakdown: [
    { status: "new", count: 4 },
    { status: "contacted", count: 6 },
    { status: "follow_up", count: 3 },
    { status: "won", count: 1 },
    { status: "lost", count: 0 },
  ],
  platform_breakdown: [
    { platform: "twitter", count: 6 },
    { platform: "linkedin", count: 3 },
    { platform: "manual", count: 1 },
  ],
  reminders_due_today: 2,
  last_sync_at: now.subtract(15, "minute").toISOString(),
};

async function safeFetch<T>(path: string, fallback: T): Promise<T> {
  try {
    const response = await fetch(`${API_BASE_URL}${path}`);
    if (!response.ok) {
      throw new Error(`Request failed with status ${response.status}`);
    }
    return (await response.json()) as T;
  } catch (error) {
    console.warn(`Falling back to placeholder data for ${path}:`, error);
    return fallback;
  }
}

export function getDashboardMetrics(): Promise<DashboardMetrics> {
  return safeFetch<DashboardMetrics>("/dashboard/summary", placeholderDashboard);
}

export function getLeads(): Promise<Lead[]> {
  return safeFetch<Lead[]>("/leads", placeholderLeads);
}

export function getLeadTimeline(leadId: number): Promise<DMMessage[]> {
  return safeFetch<DMMessage[]>(
    `/leads/${leadId}/timeline`,
    placeholderTimeline
  ).then((timeline) => timeline.filter((message) => message.lead_id === leadId));
}

export function getLeadNotes(leadId: number): Promise<Note[]> {
  return safeFetch<Note[]>(`/leads/${leadId}/notes`, placeholderNotes).then((notes) =>
    notes.filter((note) => note.lead_id === leadId)
  );
}

export function getLeadActivity(leadId: number): Promise<Activity[]> {
  return safeFetch<Activity[]>(
    `/leads/${leadId}/activity`,
    placeholderActivities
  ).then((activities) => activities.filter((activity) => !activity.lead_id || activity.lead_id === leadId));
}

export function getTodayReminders(): Promise<Reminder[]> {
  return safeFetch<Reminder[]>("/reminders/today", placeholderReminders);
}
