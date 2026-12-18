import { HttpErrorResponse, HttpInterceptorFn, HttpRequest } from '@angular/common/http';
import { inject } from '@angular/core';
import { catchError, switchMap, throwError } from 'rxjs';

import { API_URL } from '@core/api/api-config';
import { AuthService } from '@core/auth/auth.service';
import { TokenStorage } from '@core/auth/token-storage';

/** Do tych adresów nie dokładamy tokenu i nie próbujemy go odświeżać. */
const PUBLIC_ENDPOINTS = [`${API_URL}/auth/login/`, `${API_URL}/auth/refresh/`];
/** Przy wylogowaniu nie odświeżamy tokenu – sesja i tak się kończy. */
const LOGOUT_ENDPOINT = `${API_URL}/auth/logout/`;

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  if (!req.url.startsWith(API_URL) || PUBLIC_ENDPOINTS.includes(req.url)) {
    return next(req);
  }

  const auth = inject(AuthService);
  const token = inject(TokenStorage).accessToken;

  return next(withToken(req, token)).pipe(
    catchError((error: unknown) => {
      const isExpiredToken =
        error instanceof HttpErrorResponse &&
        error.status === 401 &&
        token !== null &&
        req.url !== LOGOUT_ENDPOINT;
      if (!isExpiredToken) {
        return throwError(() => error);
      }
      return auth.refreshAccessToken().pipe(
        switchMap((newToken) => next(withToken(req, newToken))),
        catchError((refreshError: unknown) => {
          auth.handleSessionExpired();
          return throwError(() => refreshError);
        }),
      );
    }),
  );
};

function withToken(req: HttpRequest<unknown>, token: string | null): HttpRequest<unknown> {
  return token ? req.clone({ setHeaders: { Authorization: `Bearer ${token}` } }) : req;
}
