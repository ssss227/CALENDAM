import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import {
  ActivatedRouteSnapshot,
  provideRouter,
  RouterStateSnapshot,
  UrlTree,
} from '@angular/router';

import { User } from '@core/models';
import { authGuard, roleGuard } from './auth.guards';
import { AuthService } from './auth.service';

const route = {} as ActivatedRouteSnapshot;
const state = { url: '/egzaminy' } as RouterStateSnapshot;

function logInAs(role: User['role']): void {
  localStorage.setItem('calendam.access', 'a1');
  TestBed.inject(AuthService).restoreSession().subscribe();
  TestBed.inject(HttpTestingController)
    .expectOne('/api/auth/me/')
    .flush({ id: 1, username: 'u', email: 'u@x.pl', first_name: '', last_name: '', role });
}

describe('guardy', () => {
  beforeEach(() => {
    localStorage.clear();
    TestBed.configureTestingModule({
      providers: [provideRouter([]), provideHttpClient(), provideHttpClientTesting()],
    });
  });

  it('authGuard wysyła niezalogowanego na /login z adresem powrotu', () => {
    const result = TestBed.runInInjectionContext(() => authGuard(route, state)) as UrlTree;
    expect(result.toString()).toBe('/login?returnUrl=%2Fegzaminy');
  });

  it('roleGuard wpuszcza administratora, a studenta nie', () => {
    logInAs('ADMIN');
    expect(TestBed.runInInjectionContext(() => roleGuard('ADMIN')(route, state))).toBe(true);

    logInAs('STUDENT');
    const result = TestBed.runInInjectionContext(() => roleGuard('ADMIN')(route, state));
    expect(result).toBeInstanceOf(UrlTree);
  });
});
