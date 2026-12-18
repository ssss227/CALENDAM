import { Component, computed, inject } from '@angular/core';
import { RouterLink } from '@angular/router';
import { AuthService } from '@core/auth/auth.service';
import { HasRoleDirective } from '@core/auth/has-role.directive';
import { ROLE_LABELS } from '@core/models';

/** Tymczasowa strona startowa do sprawdzenia logowania. Zastąpi ją kalendarz (FE-5). */
@Component({
  selector: 'app-home',
  imports: [HasRoleDirective, RouterLink],
  template: `
    @if (auth.currentUser(); as user) {
      <h1>Witaj, {{ user.first_name || user.username }}!</h1>
      <p>Twoja rola: {{ roleLabel() }}</p>
      <p *appHasRole="'ADMIN'">Ten tekst widzi tylko administrator.</p>
            <p><a routerLink="/calendar">Przejdź do kalendarza</a></p>
      <button type="button" (click)="auth.logout()">Wyloguj</button>
    }
  `,
})
export class Home {
  protected readonly auth = inject(AuthService);
  protected readonly roleLabel = computed(() => {
    const role = this.auth.role();
    return role ? ROLE_LABELS[role] : '';
  });
}
