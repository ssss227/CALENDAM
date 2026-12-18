import { inject, Injectable, signal } from '@angular/core';
import { firstValueFrom, forkJoin, map, Observable, of, shareReplay, switchMap, tap } from 'rxjs';

import { AvailabilityApi } from '@core/api/availability-api';
import { SchedulingApi } from '@core/api/scheduling-api';
import { UsersApi } from '@core/api/users-api';
import { AuthService } from '@core/auth/auth.service';
import { Availability, Exam, ExamProposal, User } from '@core/models';
import { CalendarEvent, toAvailabilityEvents, toCalendarEvents } from './calendar-events';

/** Wszystko, czego potrzebuje kalendarz administratora, pobrane naraz. */
export interface SchedulingSnapshot {
  exams: Exam[];
  users: User[];
  proposals: ExamProposal[];
  availability: Availability[];
}

/**
 * Źródło danych kalendarza (FE-5.4). Pobiera wszystko raz i trzyma w pamięci (cache),
 * a kalendarz prosi tylko o wydarzenia z widocznego zakresu dat.
 */
@Injectable({ providedIn: 'root' })
export class CalendarData {
  private readonly auth = inject(AuthService);
  private readonly scheduling = inject(SchedulingApi);
  private readonly usersApi = inject(UsersApi);
  private readonly availabilityApi = inject(AvailabilityApi);

  private cache$: Observable<SchedulingSnapshot> | null = null;

  /** Ostatnio pobrane dane – z nich korzysta lista egzaminów i panel szczegółów. */
  readonly snapshot = signal<SchedulingSnapshot | null>(null);

  /** Na razie dane ma tylko administrator – reszta ról czeka na endpointy w backendzie. */
  readonly hasData = () => this.auth.hasRole('ADMIN');

  load(): Promise<SchedulingSnapshot> {
    this.cache$ ??= this.fetchAll().pipe(
      tap((snapshot) => this.snapshot.set(snapshot)),
      shareReplay(1),
    );
    return firstValueFrom(this.cache$);
  }

  /**
   * Wydarzenia z zakresu dat. Gdy wybrano egzamin, dokładamy w tle dostępność jego komisji.
   */
  async eventsBetween(
    start: Date,
    end: Date,
    selectedExamId: number | null,
  ): Promise<CalendarEvent[]> {
    if (!this.hasData()) {
      return [];
    }
    const { exams, users, proposals, availability } = await this.load();
    const events = toCalendarEvents(exams, proposals, users);
    const selected = exams.find((exam) => exam.id === selectedExamId);
    if (selected) {
      events.push(...toAvailabilityEvents(availability, selected.participants, users));
    }
    return events.filter((event) => event.start < end && event.end > start);
  }

  /** Wymusza ponowne pobranie danych, np. po zatwierdzeniu terminu. */
  refresh(): void {
    this.cache$ = null;
  }

  private fetchAll(): Observable<SchedulingSnapshot> {
    return forkJoin({
      exams: this.scheduling.getExams(),
      users: this.usersApi.getUsers(),
      availability: this.availabilityApi.getAll(),
    }).pipe(
      switchMap((base) => {
        const planned = base.exams.filter((exam) => exam.status === 'planned');
        const proposals$ = planned.length
          ? forkJoin(planned.map((exam) => this.scheduling.getProposals(exam.id)))
          : of([]);
        return proposals$.pipe(map((lists) => ({ ...base, proposals: lists.flat() })));
      }),
    );
  }
}
