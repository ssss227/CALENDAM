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
      font-size: var(--font-size-xs);
      font-weight: 600;
      border: 1.5px solid transparent;
      box-sizing: border-box;
    }
    .avatar--none {
      background: var(--color-prussian);
      color: var(--color-white);
    }
    .avatar--available {
      background: var(--color-sapphire);
      color: var(--color-white);
    }
    .avatar--not-available {
      background: var(--color-white);
      border-color: var(--color-border);
      color: var(--color-muted);
    }
    .avatar--waiting {
      background: var(--color-white);
      border-color: var(--color-gold);
      color: var(--color-prussian);
    }
    .avatar--approved {
      background: var(--color-success);
      color: var(--color-white);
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
