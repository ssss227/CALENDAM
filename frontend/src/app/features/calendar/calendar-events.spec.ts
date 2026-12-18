import { Exam, ExamProposal, User } from '@core/models';
import { toCalendarEvents } from './calendar-events';

const student: User = {
  id: 7,
  username: 'jkowalski',
  email: 'j@x.pl',
  first_name: 'Jan',
  last_name: 'Kowalski',
  role: 'STUDENT',
};

const exam = (overrides: Partial<Exam>): Exam => ({
  id: 1,
  student: 7,
  team: 1,
  duration: '01:30:00',
  status: 'planned',
  scheduled_at: null,
  approved_by: null,
  approved_at: null,
  participants: [],
  ...overrides,
});

describe('toCalendarEvents', () => {
  it('zatwierdzony egzamin staje się wydarzeniem „confirmed” z czasem trwania', () => {
    const [event] = toCalendarEvents(
      [exam({ status: 'approved', scheduled_at: '2026-12-21T09:00:00Z' })],
      [],
      [student],
    );
    expect(event.title).toBe('Obrona: Jan Kowalski');
    expect(event.className).toBe('exam-event--confirmed');
    expect(event.end.toISOString()).toBe('2026-12-21T10:30:00.000Z');
  });

  it('pokazuje tylko propozycje czekające na decyzję', () => {
    const proposals: ExamProposal[] = [
      { id: 10, exam: 1, proposed_by: 1, proposed_at: '2026-12-22T08:00:00Z', status: 'pending' },
      { id: 11, exam: 1, proposed_by: 1, proposed_at: '2026-12-23T08:00:00Z', status: 'rejected' },
    ];
    const events = toCalendarEvents([exam({})], proposals, [student]);
    expect(events.map((e) => e.id)).toEqual(['proposal-10']);
    expect(events[0].extendedProps).toMatchObject({ kind: 'proposed', proposalId: 10 });
  });

  it('pokazuje numer, gdy nie zna nazwiska studenta', () => {
    const [event] = toCalendarEvents(
      [exam({ status: 'approved', scheduled_at: '2026-12-21T09:00:00Z' })],
      [],
      [],
    );
    expect(event.title).toBe('Obrona: #7');
  });
});
