export const EXAM_STATUSES = ['planned', 'approved'] as const;
export type ExamStatus = (typeof EXAM_STATUSES)[number];

export const PROPOSAL_STATUSES = ['pending', 'approved', 'rejected'] as const;
export type ProposalStatus = (typeof PROPOSAL_STATUSES)[number];

/** Egzamin (/api/scheduling/exams/). `duration` przychodzi jako tekst, np. "01:30:00". */
export interface Exam {
  id: number;
  student: number;
  team: number;
  duration: string;
  status: ExamStatus;
  scheduled_at: string | null;
  approved_by: number | null;
  approved_at: string | null;
  participants: number[];
}

export interface ExamProposal {
  id: number;
  exam: number;
  proposed_by: number;
  proposed_at: string;
  status: ProposalStatus;
}
