import { Routes } from '@angular/router';

const placeholder = () => import('@shared/ui/placeholder/placeholder').then((m) => m.Placeholder);

export const routes: Routes = [
  {
    path: '',
    loadComponent: () => import('@layout/shell/shell').then((m) => m.Shell),
    children: [
      { path: '', pathMatch: 'full', redirectTo: 'calendar' },
      { path: 'calendar', data: { title: 'Calendar' }, loadComponent: placeholder },
      {
        path: 'people',
        loadComponent: () => import('@features/people/people').then((m) => m.People),
      },
      { path: 'defenses', data: { title: 'Defenses' }, loadComponent: placeholder },
      { path: 'requirements', data: { title: 'Requirements' }, loadComponent: placeholder },
      { path: 'settings', data: { title: 'Settings' }, loadComponent: placeholder },
      { path: 'forbidden', data: { title: 'Access denied' }, loadComponent: placeholder },
    ],
  },
  { path: '**', data: { title: '404' }, loadComponent: placeholder },
];