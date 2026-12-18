import { Directive, effect, inject, input, TemplateRef, ViewContainerRef } from '@angular/core';

import { UserRole } from '@core/models';
import { AuthService } from './auth.service';

/**
 * Pokazuje element tylko wybranym rolom:
 * `<button *appHasRole="'ADMIN'">…</button>` albo `*appHasRole="['ADMIN', 'PROMOTER']"`.
 * To tylko ukrywanie w interfejsie – prawdziwą ochronę zapewnia backend.
 */
@Directive({ selector: '[appHasRole]' })
export class HasRoleDirective {
  private readonly auth = inject(AuthService);
  private readonly template = inject(TemplateRef<unknown>);
  private readonly container = inject(ViewContainerRef);

  readonly appHasRole = input.required<UserRole | UserRole[]>();

  private visible = false;

  constructor() {
    effect(() => {
      const roles = ([] as UserRole[]).concat(this.appHasRole());
      const allowed = this.auth.hasRole(...roles);
      if (allowed && !this.visible) {
        this.container.createEmbeddedView(this.template);
      } else if (!allowed && this.visible) {
        this.container.clear();
      }
      this.visible = allowed;
    });
  }
}
