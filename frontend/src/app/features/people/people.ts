import { HttpErrorResponse } from '@angular/common/http';
import { ChangeDetectionStrategy, Component, computed, inject, signal } from '@angular/core';
import { Avatar } from '@shared/ui/avatar/avatar';
import { Badge, BadgeVariant } from '@shared/ui/badge/badge';
import { Button } from '@shared/ui/button/button';
import { DataTable, TableColumn } from '@shared/ui/data-table/data-table';
import { Dialog } from '@shared/ui/dialog/dialog';
import { PeopleApi, UserDto, UserRole } from './people-api';
import { ROLE_BADGE, ROLE_LABEL } from './roles';
import { UserForm } from './user-form';

const TOKEN_KEY = 'dev_access_token';

@Component({
  selector: 'app-people',
  imports: [Avatar, Badge, Button, DataTable, Dialog, UserForm],
  template: `
    <header class="head">
      <div>
        <h1>People</h1>
        <p class="sub">All user accounts in Calendam</p>
      </div>
      <app-button [disabled]="!token()" (click)="editing.set('new')">+ Add user</app-button>
    </header>

    <!-- TODO: usunąć po FE-3 (token będzie z AuthService) -->
    <form class="dev" (submit)="saveToken($event, tokenInput.value)">
      <span>Dev token</span>
      <input
        #tokenInput
        [value]="token()"
        placeholder="Paste access token from /api/docs"
        autocomplete="off"
      />
      <app-button type="submit" variant="secondary">Load</app-button>
    </form>

    @if (notice()) {
      <p class="notice">{{ notice() }}</p>
    }

    <div class="filters">
      <input
        class="search"
        placeholder="Search by name, email or username"
        (input)="search.set($any($event.target).value)"
      />
      <select (change)="roleFilter.set($any($event.target).value)">
        <option value="">All roles</option>
        @for (r of roles; track r) {
          <option [value]="r">{{ roleLabel[r] }}</option>
        }
      </select>
      <select (change)="activeFilter.set($any($event.target).value)">
        <option value="">Active and inactive</option>
        <option value="active">Active only</option>
        <option value="inactive">Inactive only</option>
      </select>
    </div>

    @if (loading()) {
      <p class="state">Loading users…</p>
    } @else if (error()) {
      <p class="state state--error">{{ error() }}</p>
    } @else {
      <app-data-table
        [columns]="columns"
        [rows]="filtered()"
        [cell]="cellTpl"
        [pageSize]="5"
        emptyText="No users match the filters"
      />
    }

    <ng-template #cellTpl let-user let-column="column">
      @switch (column) {
        @case ('name') {
          <div class="person">
            <app-avatar [name]="user.first_name + ' ' + user.last_name" />
            <div>
              <strong>{{ user.first_name }} {{ user.last_name }}</strong>
              <small>{{ user.username }}</small>
            </div>
          </div>
        }
        @case ('email') {
          {{ user.email }}
        }
        @case ('role') {
          <app-badge [variant]="roleVariant(user.role)">{{ roleText(user.role) }}</app-badge>
        }
        @case ('status') {
          <app-badge [variant]="user.is_active ? 'approved' : 'rejected'">
            {{ user.is_active ? 'Active' : 'Inactive' }}
          </app-badge>
        }
        @case ('actions') {
          <div class="actions">
            <button type="button" class="link" (click)="editing.set(user)">Edit</button>
            <button
              type="button"
              class="link"
              [class.link--danger]="user.is_active"
              (click)="confirming.set(user)"
            >
              {{ user.is_active ? 'Deactivate' : 'Activate' }}
            </button>
          </div>
        }
      }
    </ng-template>

    @if (editing(); as target) {
      <app-user-form
        [token]="token()"
        [user]="target === 'new' ? null : target"
        (saved)="onSaved($event)"
        (closed)="editing.set(null)"
      />
    }

    @if (confirming(); as target) {
      <app-dialog
        [title]="target.is_active ? 'Deactivate user' : 'Activate user'"
        (closed)="confirming.set(null)"
      >
        <p>
          @if (target.is_active) {
            <strong>{{ target.first_name }} {{ target.last_name }}</strong> will no longer be able
            to log in. You can activate the account again later.
          } @else {
            <strong>{{ target.first_name }} {{ target.last_name }}</strong> will be able to log in
            again.
          }
        </p>
        <div class="confirm-actions">
          <app-button variant="secondary" (click)="confirming.set(null)">Cancel</app-button>
          <app-button (click)="toggleActive(target)">
            {{ target.is_active ? 'Deactivate' : 'Activate' }}
          </app-button>
        </div>
      </app-dialog>
    }
  `,
  styles: `
    .head {
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
    }
    .head h1 {
      margin: 0;
      font-size: var(--font-size-xl);
    }
    .sub {
      margin: var(--space-1) 0 var(--space-4);
      color: var(--color-muted);
    }
    .dev {
      display: flex;
      align-items: center;
      gap: var(--space-2);
      padding: var(--space-2) var(--space-3);
      margin-bottom: var(--space-4);
      border: 1px dashed var(--color-gold);
      border-radius: var(--radius-md);
      font-size: var(--font-size-sm);
      color: var(--color-muted);
    }
    .dev input {
      flex: 1;
    }
    .notice {
      margin: 0 0 var(--space-4);
      padding: var(--space-2) var(--space-3);
      border-radius: var(--radius-md);
      background: color-mix(in srgb, var(--color-success) 12%, white);
      color: var(--color-success);
      font-weight: 500;
    }
    .filters {
      display: flex;
      gap: var(--space-2);
      margin-bottom: var(--space-4);
    }
    .search {
      flex: 1;
    }
    input,
    select {
      font: inherit;
      padding: var(--space-2) var(--space-3);
      border: 1px solid var(--color-border);
      border-radius: var(--radius-md);
      background: var(--color-white);
      color: var(--color-text);
    }
    .person {
      display: flex;
      align-items: center;
      gap: var(--space-3);
    }
    .person div {
      display: flex;
      flex-direction: column;
    }
    .person small {
      color: var(--color-muted);
    }
    .actions {
      display: flex;
      gap: var(--space-3);
    }
    .link {
      font: inherit;
      border: none;
      background: none;
      padding: 0;
      color: var(--color-sapphire);
      cursor: pointer;
    }
    .link--danger {
      color: var(--color-rejected);
    }
    .confirm-actions {
      display: flex;
      justify-content: flex-end;
      gap: var(--space-2);
    }
    .state {
      color: var(--color-muted);
    }
    .state--error {
      color: var(--color-rejected);
    }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class People {
  private readonly api = inject(PeopleApi);

  protected readonly roles = Object.keys(ROLE_LABEL) as UserRole[];
  protected readonly roleLabel = ROLE_LABEL;
  protected readonly columns: TableColumn[] = [
    { key: 'name', label: 'Name' },
    { key: 'email', label: 'Email' },
    { key: 'role', label: 'Role' },
    { key: 'status', label: 'Status' },
    { key: 'actions', label: '' },
  ];

  protected readonly token = signal(sessionStorage.getItem(TOKEN_KEY) ?? '');
  protected readonly users = signal<UserDto[]>([]);
  protected readonly loading = signal(false);
  protected readonly error = signal('');
  protected readonly notice = signal('');
  protected readonly search = signal('');
  protected readonly roleFilter = signal('');
  protected readonly activeFilter = signal('');
  protected readonly editing = signal<UserDto | 'new' | null>(null);
  protected readonly confirming = signal<UserDto | null>(null);

  protected readonly filtered = computed(() => {
    const q = this.search().trim().toLowerCase();
    return this.users().filter(
      (u) =>
        (!q ||
          `${u.first_name} ${u.last_name} ${u.email} ${u.username}`.toLowerCase().includes(q)) &&
        (!this.roleFilter() || u.role === this.roleFilter()) &&
        (!this.activeFilter() || u.is_active === (this.activeFilter() === 'active')),
    );
  });

  protected roleText(role: UserRole): string {
    return ROLE_LABEL[role] ?? role;
  }

  protected roleVariant(role: UserRole): BadgeVariant {
    return ROLE_BADGE[role] ?? 'missing';
  }

  constructor() {
    if (this.token()) {
      this.load();
    }
  }

  protected saveToken(event: Event, value: string): void {
    event.preventDefault();
    this.token.set(value.trim());
    sessionStorage.setItem(TOKEN_KEY, this.token());
    this.load();
  }

  protected onSaved(saved: UserDto): void {
    const isNew = !this.users().some((u) => u.id === saved.id);
    this.upsert(saved);
    this.editing.set(null);
    this.notice.set(
      `${saved.first_name} ${saved.last_name} ${isNew ? 'was added' : 'was updated'}.`,
    );
  }

  protected toggleActive(user: UserDto): void {
    this.api.updateUser(this.token(), user.id, { is_active: !user.is_active }).subscribe({
      next: (saved) => {
        this.upsert(saved);
        this.confirming.set(null);
        this.notice.set(
          `${saved.first_name} ${saved.last_name} ${saved.is_active ? 'was activated' : 'was deactivated'}.`,
        );
      },
      error: (e: HttpErrorResponse) => {
        this.confirming.set(null);
        this.error.set(this.errorText(e.status));
      },
    });
  }

  private upsert(saved: UserDto): void {
    const exists = this.users().some((u) => u.id === saved.id);
    this.users.set(
      exists ? this.users().map((u) => (u.id === saved.id ? saved : u)) : [...this.users(), saved],
    );
  }

  private load(): void {
    this.loading.set(true);
    this.error.set('');
    this.notice.set('');
    this.api.getUsers(this.token()).subscribe({
      next: (users) => {
        this.users.set(users);
        this.loading.set(false);
      },
      error: (e: HttpErrorResponse) => {
        this.loading.set(false);
        this.error.set(this.errorText(e.status));
      },
    });
  }

  private errorText(status: number): string {
    if (status === 401) {
      return 'Token expired or invalid. Get a new one from /api/docs (it lasts 5 minutes).';
    }
    if (status === 403) {
      return 'This account is not an Administrator.';
    }
    return `Backend not reachable (status ${status}). Is Django running on port 8000?`;
  }
}