import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';

export type AvatarState = 'none' | 'available' | 'not-available' | 'waiting' | 'approved';

@Component({
  selector: 'app-avatar',
  template: `
    <span
      [class]="'avatar avatar--' + state()"
      [style.width.px]="size()"
      [style.height.px]="size()"
      [title]="name()"
      >{{ initials() }}</span
    >
  `,
  styles: `
    .avatar {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      border-radius: var(--radius-full);
      background: var(--color-surface);
      color: var(--color-text);
      font-size: var(--font-size-sm);
      font-weight: 600;
      border: 2px solid var(--color-border);
      box-sizing: border-box;
    }
    .avatar--available {
      border-color: var(--color-approved);
    }
    .avatar--not-available {
      border-color: var(--color-missing);
      opacity: 0.6;
    }
    .avatar--waiting {
      border-color: var(--color-proposed);
    }
    .avatar--approved {
      background: var(--color-approved);
      border-color: var(--color-approved);
      color: #fff;
    }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Avatar {
  readonly name = input.required<string>();
  readonly state = input<AvatarState>('none');
  readonly size = input(32);
  protected readonly initials = computed(() =>
    this.name()
      .split(' ')
      .filter(Boolean)
      .slice(0, 2)
      .map((p) => p[0].toUpperCase())
      .join(''),
  );
}
