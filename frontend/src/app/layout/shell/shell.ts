import { ChangeDetectionStrategy, Component, computed, signal } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { Avatar } from '@shared/ui/avatar/avatar';

type Role = 'STUDENT' | 'PROMOTER' | 'REVIEWER' | 'HEAD' | 'ADMIN';

const MENU: { label: string; path: string; roles: Role[] }[] = [
  {
    label: 'Calendar',
    path: '/calendar',
    roles: ['STUDENT', 'PROMOTER', 'REVIEWER', 'HEAD', 'ADMIN'],
  },
  { label: 'People', path: '/people', roles: ['STUDENT', 'ADMIN'] },
  { label: 'Defenses', path: '/defenses', roles: ['PROMOTER', 'REVIEWER', 'HEAD', 'ADMIN'] },
  {
    label: 'Settings',
    path: '/settings',
    roles: ['STUDENT', 'PROMOTER', 'REVIEWER', 'HEAD', 'ADMIN'],
  },
];

@Component({
  selector: 'app-shell',
  imports: [RouterOutlet, RouterLink, RouterLinkActive, Avatar],
  template: `
    <aside class="sidebar">
      <div class="logo">
        <strong>Calendam</strong>
        <small>Thesis defense management</small>
      </div>
      <nav>
        @for (item of menu(); track item.path) {
          <a [routerLink]="item.path" routerLinkActive="active">{{ item.label }}</a>
        }
      </nav>
      <div class="account">
        <app-avatar [name]="userName()" />
        <div>
          <div>{{ userName() }}</div>
          <small>My account · {{ role() }}</small>
        </div>
      </div>
    </aside>
    <main class="content"><router-outlet /></main>
  `,
  styles: `
    :host {
      display: flex;
      height: 100vh;
    }
    .sidebar {
      width: 240px;
      display: flex;
      flex-direction: column;
      border-right: 1px solid var(--color-border);
      padding: var(--space-4);
      box-sizing: border-box;
    }
    .logo {
      display: flex;
      flex-direction: column;
      margin-bottom: var(--space-6);
    }
    .logo small {
      color: var(--color-muted);
    }
    nav {
      display: flex;
      flex-direction: column;
      gap: var(--space-1);
      flex: 1;
    }
    nav a {
      padding: var(--space-2) var(--space-3);
      border-radius: var(--radius-sm);
      color: var(--color-text);
      text-decoration: none;
    }
    nav a:hover {
      background: var(--color-surface);
    }
    nav a.active {
      background: var(--color-accent);
      color: var(--color-accent-contrast);
    }
    .account {
      display: flex;
      gap: var(--space-2);
      align-items: center;
      padding-top: var(--space-4);
      border-top: 1px solid var(--color-border);
    }
    .account small {
      color: var(--color-muted);
    }
    .content {
      flex: 1;
      overflow: auto;
      padding: var(--space-6);
    }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Shell {
  // TODO FE-4.2: podmienić na currentUser z AuthService (FE-3)
  protected readonly role = signal<Role>('ADMIN');
  protected readonly userName = signal('Jan Nowak');
  protected readonly menu = computed(() => MENU.filter((m) => m.roles.includes(this.role())));
}
