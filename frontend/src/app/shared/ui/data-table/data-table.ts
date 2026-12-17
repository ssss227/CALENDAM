import { NgTemplateOutlet } from '@angular/common';
import {
  ChangeDetectionStrategy,
  Component,
  TemplateRef,
  computed,
  effect,
  input,
  signal,
} from '@angular/core';

export interface TableColumn {
  key: string;
  label: string;
}

export interface CellContext<T> {
  $implicit: T;
  column: string;
}

@Component({
  selector: 'app-data-table',
  imports: [NgTemplateOutlet],
  template: `
    <table>
      <thead>
        <tr>
          @for (col of columns(); track col.key) {
            <th>{{ col.label }}</th>
          }
        </tr>
      </thead>
      <tbody>
        @for (row of pageRows(); track $index) {
          <tr>
            @for (col of columns(); track col.key) {
              <td>
                @if (cell(); as tpl) {
                  <ng-container
                    [ngTemplateOutlet]="tpl"
                    [ngTemplateOutletContext]="{ $implicit: row, column: col.key }"
                  />
                } @else {
                  {{ $any(row)[col.key] }}
                }
              </td>
            }
          </tr>
        } @empty {
          <tr>
            <td class="empty" [attr.colspan]="columns().length">{{ emptyText() }}</td>
          </tr>
        }
      </tbody>
    </table>

    @if (pageCount() > 1) {
      <div class="pager">
        <span>{{ rangeText() }}</span>
        <button type="button" [disabled]="page() === 0" (click)="page.set(page() - 1)">‹</button>
        <span>{{ page() + 1 }} / {{ pageCount() }}</span>
        <button type="button" [disabled]="page() >= pageCount() - 1" (click)="page.set(page() + 1)">
          ›
        </button>
      </div>
    }
  `,
  styles: `
    :host {
      display: block;
      background: var(--color-surface);
      border: 1px solid var(--color-border);
      border-radius: var(--radius-lg);
      overflow: hidden;
    }
    table {
      width: 100%;
      border-collapse: collapse;
    }
    th {
      text-align: left;
      font-size: var(--font-size-sm);
      font-weight: 500;
      color: var(--color-muted);
      padding: var(--space-3) var(--space-4);
      border-bottom: 1px solid var(--color-border);
    }
    td {
      padding: var(--space-3) var(--space-4);
      border-bottom: 1px solid var(--color-sky);
      vertical-align: middle;
    }
    tbody tr:last-child td {
      border-bottom: none;
    }
    tbody tr:hover td {
      background: var(--color-sky);
    }
    .empty {
      text-align: center;
      color: var(--color-muted);
      padding: var(--space-6);
    }
    .pager {
      display: flex;
      align-items: center;
      justify-content: flex-end;
      gap: var(--space-3);
      padding: var(--space-3) var(--space-4);
      border-top: 1px solid var(--color-border);
      font-size: var(--font-size-sm);
      color: var(--color-muted);
    }
    .pager button {
      font: inherit;
      width: 28px;
      height: 28px;
      border: 1px solid var(--color-border);
      border-radius: var(--radius-md);
      background: var(--color-white);
      color: var(--color-text);
      cursor: pointer;
    }
    .pager button:disabled {
      opacity: 0.4;
      cursor: not-allowed;
    }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class DataTable<T> {
  readonly columns = input.required<TableColumn[]>();
  readonly rows = input.required<T[]>();
  readonly pageSize = input(10);
  readonly emptyText = input('No data');
  readonly cell = input<TemplateRef<CellContext<T>>>();

  protected readonly page = signal(0);
  protected readonly pageCount = computed(() =>
    Math.max(1, Math.ceil(this.rows().length / this.pageSize())),
  );
  protected readonly pageRows = computed(() => {
    const start = this.page() * this.pageSize();
    return this.rows().slice(start, start + this.pageSize());
  });
  protected readonly rangeText = computed(() => {
    const start = this.page() * this.pageSize();
    const end = Math.min(start + this.pageSize(), this.rows().length);
    return `${start + 1}–${end} of ${this.rows().length}`;
  });

  constructor() {
    effect(() => {
      this.rows();
      this.page.set(0);
    });
  }
}
