import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';

@Component({
  selector: 'app-dialog',
  template: `
    <button
      type="button"
      class="backdrop"
      aria-label="Close dialog"
      tabindex="-1"
      (click)="closed.emit()"
    ></button>
    <section class="dialog" role="dialog" aria-modal="true" [attr.aria-label]="title()">
      <header>
        <h2>{{ title() }}</h2>
        <button type="button" class="close" aria-label="Close" (click)="closed.emit()">✕</button>
      </header>
      <ng-content />
    </section>
  `,
  styles: `
    :host {
      position: fixed;
      inset: 0;
      z-index: 100;
      display: grid;
      place-items: center;
    }
    .backdrop {
      position: absolute;
      inset: 0;
      border: none;
      padding: 0;
      background: rgba(6, 26, 64, 0.4);
      cursor: default;
    }
    .dialog {
      position: relative;
      width: min(480px, calc(100vw - 32px));
      max-height: calc(100vh - 64px);
      overflow: auto;
      background: var(--color-surface);
      border-radius: var(--radius-lg);
      box-shadow: var(--shadow-md);
      padding: var(--space-6);
      box-sizing: border-box;
    }
    header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: var(--space-4);
    }
    h2 {
      margin: 0;
      font-size: var(--font-size-lg);
    }
    .close {
      border: none;
      background: transparent;
      font-size: var(--font-size-lg);
      color: var(--color-muted);
      cursor: pointer;
    }
  `,
  host: { '(document:keydown.escape)': 'closed.emit()' },
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Dialog {
  readonly title = input.required<string>();
  readonly closed = output<void>();
}