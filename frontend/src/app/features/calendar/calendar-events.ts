import { Availability, Exam, ExamProposal, User } from '@core/models';
import { parseApiDate, parseDuration } from '@shared/utils/date.utils';

export type CalendarEventKind = 'confirmed' | 'proposed';

/** Dane, które doklejamy do każdego klikalnego wydarzenia w kalendarzu (extendedProps). */
export interface CalendarEventData {
  kind: CalendarEventKind;
  examId: number;
  proposalId?: number;
  studentName: string;
}

/** Dane tła z dostępnością członka komisji (FE-5.6). Tła nie da się kliknąć. */
export interface AvailabilityEventData {
  kind: 'availability';
  userName: string;
}

/** Wydarzenie w kalendarzu – nasz własny typ, zgodny z EventInput z FullCalendar. */
export interface CalendarEvent {
  id: string;
  title: string;
  start: Date;
  end: Date;
  className: string;
  /** 'background' rysuje wydarzenie jako zacienione tło, a nie jako klocek. */
  display?: 'background';
  extendedProps: CalendarEventData | AvailabilityEventData;
}

/** „Jan Kowalski”, a gdy nie ma imienia i nazwiska – login albo numer. */
export function userDisplayName(users: User[], userId: number): string {
  const user = users.find((u) => u.id === userId);
  return user ? `${user.first_name} ${user.last_name}`.trim() || user.username : `#${userId}`;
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

  const confirmed = exams
    .filter((exam) => exam.status === 'approved' && exam.scheduled_at)
    .map((exam) =>
      buildEvent(exam, exam.scheduled_at as string, {
        kind: 'confirmed',
        examId: exam.id,
        studentName: userDisplayName(users, exam.student),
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
        studentName: userDisplayName(users, exam.student),
      });
    });

  return [...confirmed, ...proposed];
}

/**
 * Dostępność członków komisji jako tło (FE-5.6). Przedziały kilku osób nakładają się,
 * więc im ciemniejsze tło, tym więcej osób jest wtedy wolnych.
 */
export function toAvailabilityEvents(
  slots: Availability[],
  memberIds: number[],
  users: User[],
): CalendarEvent[] {
  return slots
    .filter((slot) => memberIds.includes(slot.user))
    .map((slot) => {
      const userName = userDisplayName(users, slot.user);
      return {
        id: `availability-${slot.id}`,
        title: userName,
        start: parseApiDate(slot.starts_at) as Date,
        end: parseApiDate(slot.ends_at) as Date,
        className: 'availability-event',
        display: 'background',
        extendedProps: { kind: 'availability', userName },
      };
    });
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
