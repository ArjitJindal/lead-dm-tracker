export type Platform = "twitter" | "linkedin" | "manual";
export type LeadStatus = "new" | "contacted" | "follow_up" | "won" | "lost";
export type LeadTagType = "custom" | "preset";

export interface Tag {
  id: number;
  name: string;
  color?: string | null;
  type: LeadTagType;
  created_at?: string;
  updated_at?: string;
}

export interface Lead {
  id: number;
  name: string;
  handle?: string | null;
  platform: Platform;
  status: LeadStatus;
  headline?: string | null;
  location?: string | null;
  snippet?: string | null;
  last_message_at?: string | null;
  created_at: string;
  updated_at: string;
  tags: Tag[];
}

export interface DMMessage {
  id: number;
  lead_id: number;
  sender: string;
  body: string;
  sent_at: string;
  direction: "inbound" | "outbound";
  external_id?: string | null;
  created_at: string;
  updated_at: string;
}

export interface Note {
  id: number;
  lead_id: number;
  content: string;
  created_at: string;
  updated_at: string;
}

export interface Reminder {
  id: number;
  lead_id: number;
  remind_at: string;
  message?: string | null;
  notification_channel: string;
  is_done: boolean;
  created_at: string;
  updated_at: string;
}

export type ActivityType =
  | "dm_received"
  | "dm_sent"
  | "tag_added"
  | "note_added"
  | "reminder_created"
  | "reminder_completed"
  | "status_changed";

export interface Activity {
  id: number;
  lead_id?: number | null;
  type: ActivityType;
  description: string;
  metadata?: string | null;
  created_at: string;
  updated_at: string;
}

export interface DashboardMetrics {
  total_leads: number;
  status_breakdown: Array<{ status: LeadStatus; count: number }>;
  platform_breakdown: Array<{ platform: Platform; count: number }>;
  reminders_due_today: number;
  last_sync_at?: string | null;
}
