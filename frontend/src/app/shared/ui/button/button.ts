import { ChangeDetectionStrategy, Component, input } from '@angular/core';

@Component({
  selector: 'app-button',
  template: `
    <button [type]="type()" [class]="'btn btn--' + variant()" [disabled]="disabled()">
      <ng-content />
    </button>
  `,
  styles: `
    .btn {
      font: inherit;
      cursor: pointer;
      border-radius: var(--radius-sm);
      padding: var(--space-2) var(--space-4);
      border: 1px solid transparent;
      display: inline-flex;
      align-items: center;
      gap: var(--space-2);
    }
    .btn:disabled {
      opacity: 0.5;
      cursor: not-allowed;
    }
    .btn--primary {
      background: var(--color-accent);
      color: var(--color-accent-contrast);
    }
    .btn--secondary {
      background: transparent;
      color: var(--color-accent);
      border-color: var(--color-accent);
    }
    .btn--icon {
      background: transparent;
      padding: var(--space-1);
      border-radius: var(--radius-full);
      color: var(--color-text);
    }
    .btn--icon:hover {
      background: var(--color-surface);
    }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Button {
  readonly variant = input<'primary' | 'secondary' | 'icon'>('primary');
  readonly type = input<'button' | 'submit'>('button');
  readonly disabled = input(false);
}
