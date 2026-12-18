import { HttpErrorResponse } from '@angular/common/http';
import { Component, computed, inject, input, output, signal } from '@angular/core';
import { Observable } from 'rxjs';

import { SchedulingApi } from '@core/api/scheduling-api';
import { formatDateTime, formatTime, parseDuration } from '@shared/utils/date.utils';
import { CalendarData } from '../calendar-data';
import { CalendarEventData, userDisplayName } from '../calendar-events';

/** Komunikaty z backendu (409/400) przetłumaczone na polski. */
const API_MESSAGES: Record<string, string> = {
  'Exam is already scheduled.': 'Ten egzamin ma już ustalony termin.',
  'Participant availability has changed.':
    'Ktoś z komisji nie jest już dostępny w tym terminie. Odśwież kalendarz.',
  'A participant has a conflicting exam.': 'Ktoś z uczestników ma w tym czasie inny egzamin.',
  'Exam has no eligible participants.': 'Egzamin nie ma przypisanej komisji.',
};

/** Zamienia błąd z API na zdanie dla użytkownika. */
export function proposalErrorMessage(error: HttpErrorResponse): string {
  const detail: unknown = error.error?.detail;
  if (typeof detail === 'string') {
    return API_MESSAGES[detail] ?? detail;
  }
  return 'Nie udało się zapisać zmian. Spróbuj ponownie.';
}

/** Panel ze szczegółami klikniętego wydarzenia (FE-5.9) i decyzją administratora (FE-8). */
@Component({
  selector: 'app-event-details',
  templateUrl: './event-details.html',
  styleUrl: './event-details.scss',
})
export class EventDetails {
  private readonly scheduling = inject(SchedulingApi);
  private readonly data = inject(CalendarData);

  readonly event = input.required<CalendarEventData>();
  readonly closed = output();
  /** Coś się zmieniło w backendzie – strona ma odświeżyć kalendarz. */
  readonly changed = output();

  protected readonly busy = signal(false);
  protected readonly error = signal<string | null>(null);

  protected readonly details = computed(() => {
    const event = this.event();
    const snapshot = this.data.snapshot();
    const exam = snapshot?.exams.find((e) => e.id === event.examId);
    if (!snapshot || !exam) {
      return null;
    }
    const startIso =
      event.kind === 'confirmed'
        ? exam.scheduled_at
        : snapshot.proposals.find((p) => p.id === event.proposalId)?.proposed_at;
    if (!startIso) {
      return null;
    }
    const minutes = parseDuration(exam.duration);
    const end = new Date(new Date(startIso).getTime() + minutes * 60_000);
    return {
      when: `${formatDateTime(startIso)}–${formatTime(end)}`,
      minutes,
      committee: exam.participants.map((id) => userDisplayName(snapshot.users, id)),
    };
  });

  protected approve(): void {
    this.run(this.scheduling.approveProposal(this.event().proposalId as number));
  }

  protected reject(): void {
    this.run(this.scheduling.rejectProposal(this.event().proposalId as number));
  }

  private run(request: Observable<unknown>): void {
    this.busy.set(true);
    this.error.set(null);
    request.subscribe({
      next: () => {
        this.busy.set(false);
        this.changed.emit();
      },
      error: (err: HttpErrorResponse) => {
        this.busy.set(false);
        this.error.set(proposalErrorMessage(err));
      },
    });
  }
}
