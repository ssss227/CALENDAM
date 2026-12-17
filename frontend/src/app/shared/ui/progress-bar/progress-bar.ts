import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';

@Component({
  selector: 'app-progress-bar',
  template: `
    <div class="head">
      <span>{{ label() }}</span><strong>{{ percent() }}%</strong>
    </div>
    <div class="track"><div class="fill" [style.width.%]="percent()"></div></div>
    @if (description()) {
      <p class="desc">{{ description() }}</p>
    }
  `,
  styles: `
    .head {
      display: flex;
      justify-content: space-between;
      margin-bottom: var(--space-1);
    }
    .track {
      height: 8px;
      background: var(--color-border);
      border-radius: var(--radius-full);
      overflow: hidden;
    }
    .fill {
      height: 100%;
      background: var(--color-approved);
      transition: width 0.3s;
    }
    .desc {
      margin: var(--space-1) 0 0;
      color: var(--color-muted);
      font-size: var(--font-size-sm);
    }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ProgressBar {
  readonly label = input('Defense readiness');
  readonly value = input.required<number>();
  readonly max = input(100);
  readonly description = input('');
  protected readonly percent = computed(() =>
    Math.round(Math.min(100, Math.max(0, (this.value() / this.max()) * 100))),
  );
}
