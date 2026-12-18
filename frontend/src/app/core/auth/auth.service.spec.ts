import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { provideRouter, Router } from '@angular/router';

import { authInterceptor } from '@core/http/auth.interceptor';
import { User } from '@core/models';
import { AuthService } from './auth.service';
import { TokenStorage } from './token-storage';

const ADMIN: User = {
  id: 1,
  username: 'admin',
  email: 'admin@example.com',
  first_name: 'Anna',
  last_name: 'Nowak',
  role: 'ADMIN',
};

describe('AuthService', () => {
  let auth: AuthService;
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
    auth = TestBed.inject(AuthService);
    storage = TestBed.inject(TokenStorage);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('loguje: zapisuje tokeny i pobiera użytkownika', () => {
    auth.login({ username: 'admin', password: 'tajne' }).subscribe();

    http.expectOne('/api/auth/login/').flush({ access: 'a1', refresh: 'r1' });
    const me = http.expectOne('/api/auth/me/');
    expect(me.request.headers.get('Authorization')).toBe('Bearer a1');
    me.flush(ADMIN);

    expect(storage.accessToken).toBe('a1');
    expect(auth.currentUser()).toEqual(ADMIN);
    expect(auth.hasRole('ADMIN')).toBe(true);
    expect(auth.hasRole('STUDENT')).toBe(false);
  });

  it('przy wylogowaniu wysyła refresh token z nagłówkiem i czyści sesję', () => {
    storage.save({ access: 'a1', refresh: 'r1' });
    const navigate = vi.spyOn(TestBed.inject(Router), 'navigateByUrl').mockResolvedValue(true);

    auth.logout();

    const req = http.expectOne('/api/auth/logout/');
    expect(req.request.body).toEqual({ refresh: 'r1' });
    expect(req.request.headers.get('Authorization')).toBe('Bearer a1');
    req.flush(null, { status: 205, statusText: 'Reset Content' });

    expect(storage.accessToken).toBeNull();
    expect(auth.isLoggedIn()).toBe(false);
    expect(navigate).toHaveBeenCalledWith('/login');
  });

  it('odtwarza sesję, gdy w przeglądarce jest token', () => {
    storage.save({ access: 'a1', refresh: 'r1' });
    auth.restoreSession().subscribe();
    http.expectOne('/api/auth/me/').flush(ADMIN);
    expect(auth.currentUser()).toEqual(ADMIN);
  });
});
