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
      border-radius: var(--radius-full);
      font-size: var(--font-size-sm);
      font-weight: 500;
      white-space: nowrap;
    }
    .badge--proposed {
      background: color-mix(in srgb, var(--color-proposed) 15%, white);
      color: var(--color-proposed);
    }
    .badge--confirmed,
    .badge--approved {
      background: color-mix(in srgb, var(--color-approved) 15%, white);
      color: var(--color-approved);
    }
    .badge--submitted {
      background: color-mix(in srgb, var(--color-accent) 12%, white);
      color: var(--color-accent);
    }
    .badge--rejected {
      background: color-mix(in srgb, var(--color-rejected) 15%, white);
      color: var(--color-rejected);
    }
    .badge--missing {
      background: var(--color-surface);
      color: var(--color-muted);
    }
    .badge--count {
      background: var(--color-rejected);
      color: #fff;
      min-width: 18px;
      justify-content: center;
      padding: 0 6px;
    }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Badge {
  readonly variant = input<BadgeVariant>('missing');
}
