import {
  formatDate,
  formatDateTime,
  formatTime,
  parseApiDate,
  parseDuration,
  toApiDuration,
} from './date.utils';

describe('date.utils', () => {
  it('parsuje datę z API', () => {
    expect(parseApiDate('2026-12-16T17:30:00Z')?.toISOString()).toBe('2026-12-16T17:30:00.000Z');
  });

  it('zwraca null dla pustej lub błędnej daty', () => {
    expect(parseApiDate(null)).toBeNull();
    expect(parseApiDate('to nie data')).toBeNull();
  });

  it('formatuje w czasie polskim (zimą UTC+1)', () => {
    expect(formatTime('2026-12-16T17:30:00Z')).toBe('18:30');
    expect(formatDate('2026-12-16T17:30:00Z')).toBe('16.12.2026');
    expect(formatDateTime('2026-12-16T17:30:00Z')).toContain('18:30');
  });

  it('formatuje w czasie polskim (latem UTC+2)', () => {
    expect(formatTime('2026-06-10T08:00:00Z')).toBe('10:00');
  });

  it('zamienia czas trwania z Django na minuty i z powrotem', () => {
    expect(parseDuration('01:30:00')).toBe(90);
    expect(parseDuration('1 02:00:00')).toBe(26 * 60);
    expect(toApiDuration(90)).toBe('01:30:00');
  });
});
