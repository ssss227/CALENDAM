/** Wszystkie daty w aplikacji pokazujemy w czasie polskim, niezależnie od ustawień komputera. */
export const APP_TIME_ZONE = 'Europe/Warsaw';
const LOCALE = 'pl-PL';

/** Zamienia datę z API (ISO 8601, np. "2026-12-16T17:30:00Z") na obiekt Date. */
export function parseApiDate(value: string | null | undefined): Date | null {
  if (!value) {
    return null;
  }
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? null : date;
}

/** Zamienia Date na tekst ISO 8601 w UTC, który przyjmuje backend. */
export function toApiDate(date: Date): string {
  return date.toISOString();
}

/** Np. "16.12.2026, 18:30". */
export function formatDateTime(value: Date | string): string {
  return format(value, { dateStyle: 'short', timeStyle: 'short' });
}

/** Np. "16.12.2026". */
export function formatDate(value: Date | string): string {
  return format(value, { dateStyle: 'short' });
}

/** Np. "18:30". */
export function formatTime(value: Date | string): string {
  return format(value, { timeStyle: 'short' });
}

/** Czas trwania z Django ("01:30:00" albo "1 02:00:00") w minutach. */
export function parseDuration(value: string): number {
  const match = /^(?:(\d+) )?(\d{1,2}):(\d{2}):(\d{2})/.exec(value.trim());
  if (!match) {
    throw new Error(`Nieprawidłowy czas trwania: ${value}`);
  }
  const [, days = '0', hours, minutes] = match;
  return Number(days) * 24 * 60 + Number(hours) * 60 + Number(minutes);
}

/** Minuty na format czasu trwania przyjmowany przez Django, np. 90 → "01:30:00". */
export function toApiDuration(totalMinutes: number): string {
  const hours = Math.floor(totalMinutes / 60);
  const minutes = totalMinutes % 60;
  return `${pad(hours)}:${pad(minutes)}:00`;
}

function format(value: Date | string, options: Intl.DateTimeFormatOptions): string {
  const date = typeof value === 'string' ? parseApiDate(value) : value;
  if (!date) {
    return '';
  }
  return new Intl.DateTimeFormat(LOCALE, { ...options, timeZone: APP_TIME_ZONE }).format(date);
}

function pad(value: number): string {
  return value.toString().padStart(2, '0');
} 