import { inject, Injectable } from '@angular/core';
import { firstValueFrom, forkJoin, map, Observable, of, shareReplay, switchMap } from 'rxjs';

import { SchedulingApi } from '@core/api/scheduling-api';
import { UsersApi } from '@core/api/users-api';
import { AuthService } from '@core/auth/auth.service';
import { CalendarEvent, toCalendarEvents } from './calendar-events';

/**
 * Źródło danych kalendarza (FE-5.4). Pobiera wszystko raz i trzyma w pamięci (cache),
 * a kalendarz prosi tylko o wydarzenia z widocznego zakresu dat.
 */
@Injectable({ providedIn: 'root' })
export class CalendarData {
  private readonly auth = inject(AuthService);
  private readonly scheduling = inject(SchedulingApi);
  private readonly users = inject(UsersApi);

  private cache$: Observable<CalendarEvent[]> | null = null;

  /** Na razie dane ma tylko administrator – reszta ról czeka na endpointy w backendzie. */
  readonly hasData = () => this.auth.hasRole('ADMIN');

  eventsBetween(start: Date, end: Date): Promise<CalendarEvent[]> {
    if (!this.hasData()) {
      return Promise.resolve([]);
    }
    this.cache$ ??= this.loadAll().pipe(shareReplay(1));
    return firstValueFrom(
      this.cache$.pipe(map((events) => events.filter((event) => overlaps(event, start, end)))),
    );
  }

  /** Wymusza ponowne pobranie danych, np. po zatwierdzeniu terminu. */
  refresh(): void {
    this.cache$ = null;
  }

  private loadAll(): Observable<CalendarEvent[]> {
    return forkJoin({ exams: this.scheduling.getExams(), users: this.users.getUsers() }).pipe(
      switchMap(({ exams, users }) => {
        const planned = exams.filter((exam) => exam.status === 'planned');
        const proposals$ = planned.length
          ? forkJoin(planned.map((exam) => this.scheduling.getProposals(exam.id)))
          : of([]);
        return proposals$.pipe(map((lists) => toCalendarEvents(exams, lists.flat(), users)));
      }),
    );
  }
}

function overlaps(event: CalendarEvent, start: Date, end: Date): boolean {
  return event.start < end && event.end > start;
}
