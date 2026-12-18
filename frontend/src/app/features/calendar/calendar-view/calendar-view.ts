import { Component, computed, input, output, ViewEncapsulation } from '@angular/core';
import {
  CalendarOptions,
  EventInput,
  EventSourceFuncInfo,
  FullCalendarModule,
} from '@fullcalendar/angular';
import dayGridPlugin from '@fullcalendar/angular/daygrid';
import interactionPlugin from '@fullcalendar/angular/interaction';
import plLocale from '@fullcalendar/angular/locales/pl';
import classicTheme from '@fullcalendar/angular/themes/classic';
import timeGridPlugin from '@fullcalendar/angular/timegrid';

import { APP_TIME_ZONE } from '@shared/utils/date.utils';
import { CalendarEventData } from '../calendar-events';

/** Funkcja, którą kalendarz woła przy każdej zmianie widocznego zakresu dat. */
export type CalendarEventSource = (start: Date, end: Date) => Promise<EventInput[]>;

/**
 * Nasza „obudowa” FullCalendar (FE-5.1). Reszta aplikacji używa tylko tego komponentu,
 * więc gdyby kiedyś trzeba było zmienić bibliotekę albo jej wersję, zmienia się jedno miejsce.
 */
@Component({
  selector: 'app-calendar-view',
  imports: [FullCalendarModule],
  template: `<full-calendar [options]="options()" />`,
  styleUrl: './calendar-view.scss',
  // Style FullCalendar muszą działać na elementach, które tworzy biblioteka, a nie Angular.
  encapsulation: ViewEncapsulation.None,
})
export class CalendarView {
  readonly events = input.required<CalendarEventSource>();
  readonly eventSelected = output<CalendarEventData>();

  protected readonly options = computed<CalendarOptions>(() => {
    const source = this.events();
    return {
      plugins: [classicTheme, dayGridPlugin, timeGridPlugin, interactionPlugin],
      initialView: 'dayGridMonth',
      locales: [plLocale],
      locale: 'pl',
      firstDay: 0, // tydzień od niedzieli, jak w makiecie z Figmy
      timeZone: APP_TIME_ZONE,
      headerToolbar: {
        start: 'prev,next today',
        center: 'title',
        end: 'dayGridMonth,timeGridWeek',
      },
      events: (info: EventSourceFuncInfo) => source(info.start, info.end),
      eventClick: (info) => this.eventSelected.emit(info.event.extendedProps as CalendarEventData),
    };
  });
}
