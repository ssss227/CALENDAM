import { Routes } from '@angular/router';

import { authGuard, guestGuard } from '@core/auth/auth.guards';

export const routes: Routes = [
  {
    path: 'login',
    canActivate: [guestGuard],
    loadComponent: () => import('@features/auth/login/login').then((m) => m.Login),
  },
  {
    path: 'calendar',
    canActivate: [authGuard],
    loadComponent: () => import('@features/calendar/calendar-page').then((m) => m.CalendarPage),
  },
  {
    path: '',
    canActivate: [authGuard],
    loadComponent: () => import('@features/home/home').then((m) => m.Home),
  },
  { path: '**', redirectTo: '' },
];
