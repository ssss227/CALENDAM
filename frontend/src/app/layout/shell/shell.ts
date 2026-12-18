import { ChangeDetectionStrategy, Component, computed, signal } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { ActionCenter } from '@features/action-center/action-center';
import { Avatar } from '@shared/ui/avatar/avatar';
import { environment } from '../../../environments/environment';

type Role = 'STUDENT' | 'PROMOTER' | 'REVIEWER' | 'HEAD_OF_EXAM_TEAM' | 'ADMIN';

const ROLE_LABEL: Record<Role, string> = {
  STUDENT: 'Student',
  PROMOTER: 'Supervisor',
  REVIEWER: 'Reviewer',
  HEAD_OF_EXAM_TEAM: 'Head of Exam Team',
  ADMIN: 'Administrator',
};

const DEV_ROLE_KEY = 'dev_role';

const MENU: { label: string; path: string; roles: Role[] }[] = [
  {
    label: 'Calendar',
    path: '/calendar',
    roles: ['STUDENT', 'PROMOTER', 'REVIEWER', 'HEAD_OF_EXAM_TEAM', 'ADMIN'],
  },
  { label: 'People', path: '/people', roles: ['STUDENT', 'ADMIN'] },
  {
    label: 'Defenses',
    path: '/defenses',
    roles: ['PROMOTER', 'REVIEWER', 'HEAD_OF_EXAM_TEAM', 'ADMIN'],
  },
];

@Component({
  selector: 'app-shell',
  imports: [RouterOutlet, RouterLink, RouterLinkActive, Avatar, ActionCenter],
  template: `
    <aside class="sidebar">
      <div class="logo">
        <div class="logo__mark">C</div>
        <div>
          <strong>Calendam</strong>
          <small>Thesis defense management</small>
        </div>
      </div>

      <span class="section">Menu</span>
      <nav>
        @for (item of menu(); track item.path) {
          <a [routerLink]="item.path" routerLinkActive="active">{{ item.label }}</a>
        }
      </nav>

      <div class="bottom">
        @if (devMode) {
          <!-- TODO: usunąć po FE-3 (rola będzie z currentUser) -->
          <label class="dev-role">
            Dev role
            <select [value]="role()" (change)="setRole($any($event.target).value)">
              @for (r of roles; track r) {
                <option [value]="r">{{ roleNames[r] }}</option>
              }
            </select>
          </label>
        }
        <a routerLink="/settings" routerLinkActive="active">Settings</a>
        <button type="button" class="account">
          <app-avatar [name]="userName()" [size]="36" />
          <span class="account__text">
            <strong>{{ userName() }}</strong>
            <small>My account · {{ roleLabel() }}</small>
          </span>
          <span class="account__chevron">⌃⌄</span>
        </button>
      </div>
    </aside>
    <main class="content"><router-outlet /></main>
    @if (role() === 'STUDENT') {
      <app-action-center />
    }
  `,
  styles: `
    :host {
      display: flex;
      height: 100vh;
      background: var(--color-bg);
    }
    .sidebar {
      width: 256px;
      flex-shrink: 0;
      display: flex;
      flex-direction: column;
      background: var(--color-sidebar);
      border-right: 1px solid var(--color-border);
      padding: var(--space-6) var(--space-4) var(--space-4);
      box-sizing: border-box;
    }
    .logo {
      display: flex;
      align-items: center;
      gap: var(--space-3);
      margin-bottom: var(--space-6);
    }
    .logo__mark {
      width: 32px;
      height: 32px;
      border-radius: var(--radius-full);
      background: var(--color-prussian);
      color: var(--color-white);
      display: grid;
      place-items: center;
      font-weight: 700;
    }
    .logo strong {
      display: block;
      font-size: var(--font-size-lg);
    }
    .logo small {
      color: var(--color-muted);
      font-size: var(--font-size-xs);
    }
    .section {
      color: var(--color-muted);
      font-size: var(--font-size-xs);
      margin: 0 0 var(--space-2) var(--space-2);
    }
    nav {
      display: flex;
      flex-direction: column;
      gap: var(--space-1);
      flex: 1;
    }
    a {
      padding: var(--space-3) var(--space-4);
      border-radius: var(--radius-md);
      color: var(--color-text);
      text-decoration: none;
      font-weight: 500;
    }
    a:hover {
      background: color-mix(in srgb, var(--color-sapphire) 8%, var(--color-sky));
    }
    a.active {
      background: var(--color-sapphire);
      color: var(--color-white);
    }
    .bottom {
      display: flex;
      flex-direction: column;
      gap: var(--space-2);
    }
    .dev-role {
      display: flex;
      flex-direction: column;
      gap: var(--space-1);
      padding: var(--space-2);
      border: 1px dashed var(--color-gold);
      border-radius: var(--radius-md);
      font-size: var(--font-size-xs);
      color: var(--color-muted);
    }
    .dev-role select {
      font: inherit;
      font-size: var(--font-size-sm);
      padding: var(--space-1) var(--space-2);
      border: 1px solid var(--color-border);
      border-radius: var(--radius-sm);
      background: var(--color-white);
      color: var(--color-text);
    }
    .account {
      display: flex;
      align-items: center;
      gap: var(--space-3);
      width: 100%;
      padding: var(--space-2) var(--space-3);
      border: none;
      border-radius: var(--radius-md);
      background: var(--color-white);
      font: inherit;
      color: var(--color-text);
      text-align: left;
      cursor: pointer;
    }
    .account__text {
      display: flex;
      flex-direction: column;
      flex: 1;
    }
    .account__text small {
      color: var(--color-muted);
      font-size: var(--font-size-xs);
    }
    .account__chevron {
      color: var(--color-muted);
      font-size: 10px;
      writing-mode: vertical-lr;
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
  protected readonly devMode = !environment.production;
  protected readonly roles = Object.keys(ROLE_LABEL) as Role[];
  protected readonly roleNames = ROLE_LABEL;
  protected readonly role = signal<Role>(
    (sessionStorage.getItem(DEV_ROLE_KEY) as Role | null) ?? 'ADMIN',
  );
  protected readonly userName = signal('Ewa Zielińska');
  protected readonly roleLabel = computed(() => ROLE_LABEL[this.role()]);
  protected readonly menu = computed(() => MENU.filter((m) => m.roles.includes(this.role())));

  protected setRole(role: Role): void {
    this.role.set(role);
    sessionStorage.setItem(DEV_ROLE_KEY, role);
  }
}