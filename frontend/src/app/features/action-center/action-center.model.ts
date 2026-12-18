export type AttentionStatus = 'missing' | 'partial' | 'awaiting' | 'deadline';
export type AttentionIcon = 'file-x' | 'file-text' | 'upload' | 'clock';
export type ReminderIcon = 'bell' | 'calendar';

export interface AttentionItem {
  id: number;
  title: string;
  status: AttentionStatus;
  label: string;
  icon: AttentionIcon;
}

export interface Reminder {
  id: number;
  title: string;
  details: string;
  icon: ReminderIcon;
}

export interface ActionCenterData {
  studentName: string;
  requirementsDone: number;
  requirementsTotal: number;
  plannedDefense: string | null;
  attention: AttentionItem[];
  reminders: Reminder[];
}

// TODO: po FE-3 i FE-10.2 zastąpić danymi z /api/documents/me/ i /api/notifications/
export const ACTION_CENTER_MOCK: ActionCenterData = {
  studentName: 'Jan Kowalski',
  requirementsDone: 3,
  requirementsTotal: 5,
  plannedDefense: '9 Dec',
  attention: [
    {
      id: 1,
      title: 'Missing Transcript of Records',
      status: 'missing',
      label: 'Missing',
      icon: 'file-x',
    },
    {
      id: 2,
      title: 'Incomplete thesis documentation',
      status: 'partial',
      label: '2 of 4 done',
      icon: 'file-text',
    },
    {
      id: 3,
      title: 'Documents awaiting submission',
      status: 'awaiting',
      label: 'Awaiting upload',
      icon: 'upload',
    },
    {
      id: 4,
      title: 'Upcoming submission deadline',
      status: 'deadline',
      label: 'Due in 8 days',
      icon: 'clock',
    },
  ],
  reminders: [
    {
      id: 1,
      title: 'Defense date proposed',
      details: '9 Dec, 10:00 · Room A-204 · waiting for committee approval',
      icon: 'bell',
    },
    {
      id: 2,
      title: 'Meeting with Prof. Jan Nowak',
      details: 'Thu, 10 Dec · 14:00 · Room B-112',
      icon: 'calendar',
    },
  ],
};