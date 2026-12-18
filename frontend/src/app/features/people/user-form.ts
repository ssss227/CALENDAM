import { HttpErrorResponse } from '@angular/common/http';
import {
  ChangeDetectionStrategy,
  Component,
  OnInit,
  inject,
  input,
  output,
  signal,
} from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Button } from '@shared/ui/button/button';
import { Dialog } from '@shared/ui/dialog/dialog';
import { PeopleApi, UserDto, UserPayload, UserRole } from './people-api';
import { ROLE_LABEL } from './roles';

@Component({
  selector: 'app-user-form',
  imports: [ReactiveFormsModule, Dialog, Button],
  template: `
    <app-dialog [title]="user() ? 'Edit user' : 'Add user'" (closed)="closed.emit()">
      <form [formGroup]="form" (ngSubmit)="save()">
        <div class="row">
          <label>
            First name
            <input formControlName="first_name" />
            @if (fieldError('first_name'); as msg) {
              <small class="err">{{ msg }}</small>
            }
          </label>
          <label>
            Last name
            <input formControlName="last_name" />
            @if (fieldError('last_name'); as msg) {
              <small class="err">{{ msg }}</small>
            }
          </label>
        </div>
        <label>
          Username
          <input formControlName="username" autocomplete="off" />
          @if (fieldError('username'); as msg) {
            <small class="err">{{ msg }}</small>
          }
        </label>
        <label>
          Email
          <input formControlName="email" type="email" autocomplete="off" />
          @if (fieldError('email'); as msg) {
            <small class="err">{{ msg }}</small>
          }
        </label>
        <label>
          Role
          <select formControlName="role">
            @for (r of roles; track r) {
              <option [value]="r">{{ roleLabel[r] }}</option>
            }
          </select>
        </label>
        <label>
          {{ user() ? 'New password (leave empty to keep current)' : 'Initial password' }}
          <input formControlName="password" type="password" autocomplete="new-password" />
          @if (fieldError('password'); as msg) {
            <small class="err">{{ msg }}</small>
          }
        </label>

        @if (formError()) {
          <p class="err">{{ formError() }}</p>
        }

        <footer>
          <app-button variant="secondary" (click)="closed.emit()">Cancel</app-button>
          <app-button type="submit" [disabled]="saving()">
            {{ saving() ? 'Saving…' : user() ? 'Save changes' : 'Create user' }}
          </app-button>
        </footer>
      </form>
    </app-dialog>
  `,
  styles: `
    form {
      display: flex;
      flex-direction: column;
      gap: var(--space-3);
    }
    .row {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: var(--space-3);
    }
    label {
      display: flex;
      flex-direction: column;
      gap: var(--space-1);
      font-size: var(--font-size-sm);
      color: var(--color-muted);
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
    input.ng-invalid.ng-touched {
      border-color: var(--color-rejected);
    }
    .err {
      color: var(--color-rejected);
      margin: 0;
    }
    footer {
      display: flex;
      justify-content: flex-end;
      gap: var(--space-2);
      margin-top: var(--space-2);
    }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class UserForm implements OnInit {
  private readonly api = inject(PeopleApi);
  private readonly fb = inject(FormBuilder).nonNullable;

  readonly token = input.required<string>();
  readonly user = input<UserDto | null>(null);
  readonly saved = output<UserDto>();
  readonly closed = output<void>();

  protected readonly roles = Object.keys(ROLE_LABEL) as UserRole[];
  protected readonly roleLabel = ROLE_LABEL;
  protected readonly saving = signal(false);
  protected readonly formError = signal('');
  protected readonly serverErrors = signal<Record<string, string>>({});

  protected readonly form = this.fb.group({
    first_name: ['', Validators.required],
    last_name: ['', Validators.required],
    username: ['', Validators.required],
    email: ['', [Validators.required, Validators.email]],
    role: ['STUDENT' as UserRole, Validators.required],
    password: [''],
  });

  ngOnInit(): void {
    const user = this.user();
    if (user) {
      this.form.patchValue(user);
    } else {
      this.form.controls.password.addValidators(Validators.required);
    }
  }

  protected fieldError(name: keyof typeof this.form.controls): string {
    const control = this.form.controls[name];
    if (this.serverErrors()[name]) {
      return this.serverErrors()[name];
    }
    if (!control.touched || control.valid) {
      return '';
    }
    if (control.hasError('required')) {
      return 'Required';
    }
    if (control.hasError('email')) {
      return 'Invalid email';
    }
    return '';
  }

  protected save(): void {
    this.form.markAllAsTouched();
    this.serverErrors.set({});
    this.formError.set('');
    if (this.form.invalid) {
      return;
    }

    const payload: UserPayload = { ...this.form.getRawValue() };
    if (!payload.password) {
      delete payload.password;
    }

    const user = this.user();
    const request = user
      ? this.api.updateUser(this.token(), user.id, payload)
      : this.api.createUser(this.token(), payload);

    this.saving.set(true);
    request.subscribe({
      next: (saved) => {
        this.saving.set(false);
        this.saved.emit(saved);
      },
      error: (e: HttpErrorResponse) => {
        this.saving.set(false);
        if (e.status === 400 && e.error && typeof e.error === 'object') {
          const errors: Record<string, string> = {};
          for (const [key, value] of Object.entries(e.error as Record<string, unknown>)) {
            errors[key] = Array.isArray(value) ? value.join(' ') : String(value);
          }
          this.serverErrors.set(errors);
          if (errors['non_field_errors']) {
            this.formError.set(errors['non_field_errors']);
          }
        } else if (e.status === 401) {
          this.formError.set('Token expired. Get a new one from /api/docs and click Load.');
        } else {
          this.formError.set(`Could not save (status ${e.status}).`);
        }
      },
    });
  }
}