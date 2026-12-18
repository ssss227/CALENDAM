import { Component, inject, signal } from '@angular/core';

import { CalendarData } from './calendar-data';
import { CalendarEventData } from './calendar-events';
import { CalendarEventSource, CalendarView } from './calendar-view/calendar-view';

/** Ekran „Exam scheduling” – na razie wersja administratora (FE-5.1, FE-5.4). */
@Component({
  selector: 'app-calendar-page',
  imports: [CalendarView],
  template: `
    <section class="calendar-page">
      <h1>Exam scheduling</h1>

      @if (!data.hasData()) {
        <p class="calendar-page__info">
          Widok kalendarza dla Twojej roli pojawi się, gdy backend udostępni Twoje egzaminy.
        </p>
      }

      <app-calendar-view [events]="loadEvents" (eventSelected)="selected.set($event)" />

      @if (selected(); as event) {
        <p class="calendar-page__selected">
          {{ event.kind === 'confirmed' ? 'Zatwierdzona obrona' : 'Proponowany termin' }}:
          {{ event.studentName }} (egzamin #{{ event.examId }})
        </p>
      }
    </section>
  `,
  styles: `
    .calendar-page {
      padding: 24px;
      font-family: system-ui, sans-serif;
    }
    .calendar-page__info {
      color: #667;
    }
  `,
})
export class CalendarPage {
  protected readonly data = inject(CalendarData);
  protected readonly selected = signal<CalendarEventData | null>(null);
  protected readonly loadEvents: CalendarEventSource = (start, end) =>
    this.data.eventsBetween(start, end);
}
