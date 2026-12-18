import { HttpClient } from '@angular/common/http';
import { computed, inject, Injectable, signal } from '@angular/core';
import { Router } from '@angular/router';
import {
  catchError,
  finalize,
  map,
  Observable,
  of,
  shareReplay,
  switchMap,
  tap,
  throwError,
} from 'rxjs';

import { API_URL } from '@core/api/api-config';
import { LoginRequest, RefreshResponse, TokenPair, User, UserRole } from '@core/models';
import { TokenStorage } from './token-storage';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly http = inject(HttpClient);
  private readonly router = inject(Router);
  private readonly storage = inject(TokenStorage);

  private readonly user = signal<User | null>(null);
  private refreshInFlight$: Observable<string> | null = null;

  /** Zalogowany użytkownik albo null. Komponenty tylko czytają ten sygnał. */
  readonly currentUser = this.user.asReadonly();
  readonly isLoggedIn = computed(() => this.user() !== null);
  readonly role = computed(() => this.user()?.role ?? null);

  /** Logowanie: pobiera parę tokenów, zapisuje ją i ładuje dane użytkownika. */
  login(credentials: LoginRequest): Observable<User> {
    return this.http.post<TokenPair>(`${API_URL}/auth/login/`, credentials).pipe(
      tap((tokens) => this.storage.save(tokens)),
      switchMap(() => this.loadCurrentUser()),
    );
  }

  /** Pobiera /auth/me/ i zapisuje użytkownika w sygnale. */
  loadCurrentUser(): Observable<User> {
    return this.http.get<User>(`${API_URL}/auth/me/`).pipe(tap((user) => this.user.set(user)));
  }

  /**
   * Odświeża token dostępu. Gdy kilka zapytań dostanie 401 naraz, wszystkie czekają
   * na jedno odświeżenie – backend unieważnia stary refresh token po rotacji.
   */
  refreshAccessToken(): Observable<string> {
    const refresh = this.storage.refreshToken;
    if (!refresh) {
      return throwError(() => new Error('Brak refresh tokenu'));
    }
    if (!this.refreshInFlight$) {
      this.refreshInFlight$ = this.http
        .post<RefreshResponse>(`${API_URL}/auth/refresh/`, { refresh })
        .pipe(
          tap((response) =>
            this.storage.save({ access: response.access, refresh: response.refresh ?? refresh }),
          ),
          map((response) => response.access),
          finalize(() => (this.refreshInFlight$ = null)),
          shareReplay(1),
        );
    }
    return this.refreshInFlight$;
  }

  /** Wylogowanie: unieważnia refresh token w backendzie, czyści sesję i wraca do logowania. */
  logout(): void {
    const refresh = this.storage.refreshToken;
    if (refresh) {
      this.http.post(`${API_URL}/auth/logout/`, { refresh }).subscribe({ error: () => undefined });
    }
    this.clearSession();
    void this.router.navigateByUrl('/login');
  }

  /** Sesja wygasła (nie udało się odświeżyć tokenu) – wracamy do logowania. */
  handleSessionExpired(): void {
    const returnUrl = this.router.url;
    this.clearSession();
    void this.router.navigate(['/login'], { queryParams: { returnUrl } });
  }

  /** Przy starcie aplikacji: jeśli mamy token, próbujemy odtworzyć zalogowanego użytkownika. */
  restoreSession(): Observable<User | null> {
    if (!this.storage.accessToken) {
      return of(null);
    }
    return this.loadCurrentUser().pipe(
      catchError(() => {
        this.clearSession();
        return of(null);
      }),
    );
  }

  hasRole(...roles: UserRole[]): boolean {
    const role = this.role();
    return role !== null && roles.includes(role);
  }

  private clearSession(): void {
    this.storage.clear();
    this.user.set(null);
  }
}
