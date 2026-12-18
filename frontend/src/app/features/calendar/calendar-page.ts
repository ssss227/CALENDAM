import { HttpErrorResponse } from '@angular/common/http';
import { Component, computed, inject, signal, viewChild } from '@angular/core';

import { SchedulingApi } from '@core/api/scheduling-api';
import { parseApiDate } from '@shared/utils/date.utils';
import { CalendarData } from './calendar-data';
import { CalendarEventData, userDisplayName } from './calendar-events';
import { CalendarEventSource, CalendarView } from './calendar-view/calendar-view';
import { EventDetails, proposalErrorMessage } from './event-details/event-details';

/** Ekran „Exam scheduling” – na razie wersja administratora (FE-5.4, FE-5.6, FE-5.9). */
@Component({
  selector: 'app-calendar-page',
  imports: [CalendarView, EventDetails],
  templateUrl: './calendar-page.html',
  styleUrl: './calendar-page.scss',
  host: { '(document:keydown.escape)': 'selected.set(null)' },
})
export class CalendarPage {
  protected readonly data = inject(CalendarData);
  private readonly scheduling = inject(SchedulingApi);
  private readonly calendar = viewChild.required(CalendarView);

  protected readonly selected = signal<CalendarEventData | null>(null);
  protected readonly selectedExamId = signal<number | null>(null);
  protected readonly message = signal<string | null>(null);

  /** Kalendarz woła tę funkcję sam – za każdym razem czyta aktualnie wybrany egzamin. */
  protected readonly loadEvents: CalendarEventSource = (start, end) =>
    this.data.eventsBetween(start, end, this.selectedExamId());

  /** Pozycje listy „Egzamin” – liczone z danych, które pobrał kalendarz. */
  protected readonly examOptions = computed(() => {
    const snapshot = this.data.snapshot();
    if (!snapshot) {
      return [];
    }
    return snapshot.exams.map((exam) => {
      const pending = snapshot.proposals.filter(
        (p) => p.exam === exam.id && p.status === 'pending',
      );
      return {
        id: exam.id,
        label: `${userDisplayName(snapshot.users, exam.student)} (${exam.status === 'approved' ? 'zatwierdzony' : 'planowany'})`,
        canGenerate: exam.status === 'planned' && pending.length === 0,
        // Dzień, który pokażemy po wybraniu egzaminu: termin obrony albo pierwsza propozycja.
        focus: parseApiDate(exam.scheduled_at ?? pending[0]?.proposed_at),
      };
    });
  });

  protected readonly selectedOption = computed(() =>
    this.examOptions().find((option) => option.id === this.selectedExamId()),
  );

  protected onExamChange(event: Event): void {
    const value = (event.target as HTMLSelectElement).value;
    this.selectedExamId.set(value ? Number(value) : null);
    this.selected.set(null);
    this.message.set(null);
    this.calendar().refetch();
    const focus = this.selectedOption()?.focus;
    if (focus) {
      this.calendar().showWeek(focus);
    }
  }

  protected generateProposals(examId: number): void {
    this.message.set(null);
    this.scheduling.generateProposals(examId).subscribe({
      next: (proposals) => {
        this.message.set(`Dodano propozycje terminów: ${proposals.length}.`);
        this.reload();
        const first = parseApiDate(proposals[0]?.proposed_at);
        if (first) {
          this.calendar().showWeek(first);
        }
      },
      error: (err: HttpErrorResponse) => this.message.set(proposalErrorMessage(err)),
    });
  }

  /** Po zmianie w backendzie: pobierz dane od nowa i zamknij panel szczegółów. */
  protected reload(): void {
    this.selected.set(null);
    this.data.refresh();
    this.calendar().refetch();
  }
}
