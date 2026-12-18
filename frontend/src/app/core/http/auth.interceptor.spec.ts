import { HttpClient, provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { provideRouter, Router } from '@angular/router';

import { TokenStorage } from '@core/auth/token-storage';
import { authInterceptor } from './auth.interceptor';

describe('authInterceptor', () => {
  let client: HttpClient;
  let storage: TokenStorage;
  let http: HttpTestingController;

  beforeEach(() => {
    localStorage.clear();
    TestBed.configureTestingModule({
      providers: [
        provideRouter([]),
        provideHttpClient(withInterceptors([authInterceptor])),
        provideHttpClientTesting(),
      ],
    });
    client = TestBed.inject(HttpClient);
    storage = TestBed.inject(TokenStorage);
    http = TestBed.inject(HttpTestingController);
    storage.save({ access: 'stary', refresh: 'r1' });
  });

  afterEach(() => http.verify());

  it('nie dokłada tokenu do adresów spoza API', () => {
    client.get('https://example.com/plik.json').subscribe();
    const req = http.expectOne('https://example.com/plik.json');
    expect(req.request.headers.has('Authorization')).toBe(false);
    req.flush({});
  });

  it('przy 401 odświeża token raz dla wielu zapytań i je powtarza', () => {
    const results: unknown[] = [];
    client.get('/api/exams/').subscribe((r) => results.push(r));
    client.get('/api/students/').subscribe((r) => results.push(r));

    http.expectOne('/api/exams/').flush(null, { status: 401, statusText: 'Unauthorized' });
    http.expectOne('/api/students/').flush(null, { status: 401, statusText: 'Unauthorized' });

    const refresh = http.expectOne('/api/auth/refresh/');
    expect(refresh.request.body).toEqual({ refresh: 'r1' });
    refresh.flush({ access: 'nowy', refresh: 'r2' });

    const retries = http.match((req) => req.headers.get('Authorization') === 'Bearer nowy');
    expect(retries.length).toBe(2);
    retries.forEach((req) => req.flush({ ok: true }));

    expect(results).toEqual([{ ok: true }, { ok: true }]);
    expect(storage.refreshToken).toBe('r2');
  });

  it('wylogowuje, gdy odświeżenie się nie uda', () => {
    const navigate = vi.spyOn(TestBed.inject(Router), 'navigate').mockResolvedValue(true);
    client.get('/api/exams/').subscribe({ error: () => undefined });

    http.expectOne('/api/exams/').flush(null, { status: 401, statusText: 'Unauthorized' });
    http.expectOne('/api/auth/refresh/').flush(null, { status: 401, statusText: 'Unauthorized' });

    expect(storage.accessToken).toBeNull();
    expect(navigate).toHaveBeenCalled();
  });
});
