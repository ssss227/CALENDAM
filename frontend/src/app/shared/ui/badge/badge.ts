import { ChangeDetectionStrategy, Component, input } from '@angular/core';

export type BadgeVariant =
  'proposed' | 'confirmed' | 'missing' | 'submitted' | 'approved' | 'rejected' | 'count';

@Component({
  selector: 'app-badge',
  template: `<span [class]="'badge badge--' + variant()"><ng-content /></span>`,
  styles: `
    .badge {
      display: inline-flex;
      align-items: center;
      padding: 2px var(--space-2);
      border-radius: var(--radius-sm);
      font-size: var(--font-size-sm);
      font-weight: 500;
      white-space: nowrap;
      color: var(--color-white);
    }
    .badge--proposed {
      background: var(--color-gold);
    }
    .badge--confirmed,
    .badge--approved {
      background: var(--color-success);
    }
    .badge--submitted {
      background: var(--color-sapphire);
    }
    .badge--rejected {
      background: var(--color-rejected);
    }
    .badge--missing {
      background: var(--color-dust);
      color: var(--color-prussian);
    }
    .badge--count {
      background: var(--color-rejected);
      min-width: 18px;
      justify-content: center;
      padding: 0 6px;
      border-radius: var(--radius-full);
    }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Badge {
  readonly variant = input<BadgeVariant>('missing');
}
