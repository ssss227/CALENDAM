import { Exam, ExamProposal, User } from '@core/models';
import { parseApiDate, parseDuration } from '@shared/utils/date.utils';

export type CalendarEventKind = 'confirmed' | 'proposed';

/** Dane, które doklejamy do każdego wydarzenia w kalendarzu (extendedProps). */
export interface CalendarEventData {
  kind: CalendarEventKind;
  examId: number;
  proposalId?: number;
  studentName: string;
}

/** Wydarzenie w kalendarzu – nasz własny typ, zgodny z EventInput z FullCalendar. */
export interface CalendarEvent {
  id: string;
  title: string;
  start: Date;
  end: Date;
  className: string;
  extendedProps: CalendarEventData;
}

/**
 * Zamienia egzaminy i propozycje z API na wydarzenia FullCalendar.
 * Zatwierdzony egzamin → „confirmed”, propozycja czekająca na decyzję → „proposed”.
 */
export function toCalendarEvents(
  exams: Exam[],
  proposals: ExamProposal[],
  users: User[],
): CalendarEvent[] {
  const examsById = new Map(exams.map((exam) => [exam.id, exam]));
  const nameOf = (userId: number): string => {
    const user = users.find((u) => u.id === userId);
    return user ? `${user.first_name} ${user.last_name}`.trim() || user.username : `#${userId}`;
  };

  const confirmed = exams
    .filter((exam) => exam.status === 'approved' && exam.scheduled_at)
    .map((exam) =>
      buildEvent(exam, exam.scheduled_at as string, {
        kind: 'confirmed',
        examId: exam.id,
        studentName: nameOf(exam.student),
      }),
    );

  const proposed = proposals
    .filter((proposal) => proposal.status === 'pending' && examsById.has(proposal.exam))
    .map((proposal) => {
      const exam = examsById.get(proposal.exam) as Exam;
      return buildEvent(exam, proposal.proposed_at, {
        kind: 'proposed',
        examId: exam.id,
        proposalId: proposal.id,
        studentName: nameOf(exam.student),
      });
    });

  return [...confirmed, ...proposed];
}

function buildEvent(exam: Exam, startIso: string, data: CalendarEventData): CalendarEvent {
  const start = parseApiDate(startIso) as Date;
  const end = new Date(start.getTime() + parseDuration(exam.duration) * 60_000);
  const prefix = data.kind === 'confirmed' ? 'Obrona' : 'Propozycja';
  return {
    id: data.kind === 'confirmed' ? `exam-${exam.id}` : `proposal-${data.proposalId}`,
    title: `${prefix}: ${data.studentName}`,
    start,
    end,
    className: `exam-event--${data.kind}`,
    extendedProps: data,
  };
}
