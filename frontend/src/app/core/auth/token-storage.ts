import { Injectable } from '@angular/core';

import { TokenPair } from '@core/models';

const ACCESS_KEY = 'calendam.access';
const REFRESH_KEY = 'calendam.refresh';

/** Jedyne miejsce, które wie, gdzie trzymamy tokeny JWT (localStorage). */
@Injectable({ providedIn: 'root' })
export class TokenStorage {
  get accessToken(): string | null {
    return localStorage.getItem(ACCESS_KEY);
  }

  get refreshToken(): string | null {
    return localStorage.getItem(REFRESH_KEY);
  }

  save(tokens: TokenPair): void {
    localStorage.setItem(ACCESS_KEY, tokens.access);
    localStorage.setItem(REFRESH_KEY, tokens.refresh);
  }

  clear(): void {
    localStorage.removeItem(ACCESS_KEY);
    localStorage.removeItem(REFRESH_KEY);
  }
}
