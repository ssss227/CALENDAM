import {
  ChangeDetectionStrategy,
  Component,
  ElementRef,
  computed,
  input,
  signal,
  viewChild,
} from '@angular/core';
import { RouterLink } from '@angular/router';
import { Avatar } from '@shared/ui/avatar/avatar';
import { ACTION_CENTER_MOCK, ActionCenterData } from './action-center.model';

@Component({
  selector: 'app-action-center',
  imports: [Avatar, RouterLink],
  template: `
    @if (!open()) {
      <button
        #toggle
        type="button"
        class="toggle"
        aria-label="Open action center"
        (click)="show()"
      >
        <svg viewBox="0 0 24 24"><path d="M15 6l-6 6 6 6" /></svg>
        @if (attentionCount()) {
          <span class="count">{{ attentionCount() }}</span>
        }
      </button>
    }

    @if (open()) {
      <button
        type="button"
        class="outside"
        aria-label="Close action center"
        tabindex="-1"
        (click)="hide()"
      ></button>
    }

    <aside class="panel" [class.panel--open]="open()" [attr.aria-hidden]="!open()">
      <header class="hello">
        <app-avatar [name]="data().studentName" [size]="44" state="available" />
        <div>
          <strong>{{ greeting() }}, {{ firstName() }}</strong>
          <small>Your action center</small>
        </div>
        <button
          #close
          type="button"
          class="close"
          aria-label="Close action center"
          [attr.tabindex]="open() ? 0 : -1"
          (click)="hide()"
        >
          <svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18" /></svg>
        </button>
      </header>

      <section class="card readiness">
        <div class="readiness__head">
          <span>Defense readiness</span>
          <strong>{{ readiness() }}%</strong>
        </div>
        <div class="track"><div class="fill" [style.width.%]="readiness()"></div></div>
        <p>
          {{ data().requirementsDone }} of {{ data().requirementsTotal }} requirements completed
          @if (data().plannedDefense) {
            · defense planned for {{ data().plannedDefense }}
          }
        </p>
      </section>

      <h3>
        Needs your attention
        <span class="count count--inline">{{ attentionCount() }}</span>
      </h3>
      <ul class="attention">
        @for (item of data().attention; track item.id) {
          <li>
            <a
              class="card item"
              routerLink="/requirements"
              [attr.tabindex]="open() ? 0 : -1"
              (click)="hide()"
            >
              <span class="icon" [class]="'icon icon--' + item.status">
                <svg viewBox="0 0 24 24">
                  @switch (item.icon) {
                    @case ('file-x') {
                      <path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z" />
                      <path d="M14 3v5h5M10 12l4 4M14 12l-4 4" />
                    }
                    @case ('file-text') {
                      <path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z" />
                      <path d="M14 3v5h5M9 13h6M9 17h6" />
                    }
                    @case ('upload') {
                      <path d="M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4M12 3v12M7 8l5-5 5 5" />
                    }
                    @case ('clock') {
                      <circle cx="12" cy="12" r="9" />
                      <path d="M12 7v5l3 2" />
                    }
                  }
                </svg>
              </span>
              <span class="item__text">
                <strong>{{ item.title }}</strong>
                <span class="status" [class]="'status status--' + item.status">{{
                  item.label
                }}</span>
              </span>
              <svg class="chevron" viewBox="0 0 24 24"><path d="M9 6l6 6-6 6" /></svg>
            </a>
          </li>
        }
      </ul>

      <h3>Reminders</h3>
      <ul class="reminders">
        @for (r of data().reminders; track r.id) {
          <li>
            <svg viewBox="0 0 24 24">
              @if (r.icon === 'bell') {
                <path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4zM10 20a2 2 0 0 0 4 0" />
              } @else {
                <rect x="4" y="5" width="16" height="16" rx="2" />
                <path d="M4 10h16M9 3v4M15 3v4" />
              }
            </svg>
            <div>
              <strong>{{ r.title }}</strong>
              <small>{{ r.details }}</small>
            </div>
          </li>
        }
      </ul>

      <a
        class="all"
        routerLink="/requirements"
        [attr.tabindex]="open() ? 0 : -1"
        (click)="hide()"
        >Open all requirements</a
      >
    </aside>
  `,
  styles: `
    svg {
      width: 20px;
      height: 20px;
      fill: none;
      stroke: currentColor;
      stroke-width: 2;
      stroke-linecap: round;
      stroke-linejoin: round;
      flex-shrink: 0;
    }
    .toggle {
      position: fixed;
      right: 24px;
      top: 50%;
      z-index: 50;
      width: 44px;
      height: 44px;
      border: none;
      border-radius: var(--radius-full);
      background: var(--color-prussian);
      color: var(--color-white);
      display: grid;
      place-items: center;
      box-shadow: var(--shadow-md);
      cursor: pointer;
    }
    .count {
      display: inline-grid;
      place-items: center;
      min-width: 18px;
      height: 18px;
      padding: 0 5px;
      box-sizing: border-box;
      border-radius: var(--radius-full);
      background: #f07070;
      color: var(--color-white);
      font-size: var(--font-size-xs);
      font-weight: 600;
    }
    .toggle .count {
      position: absolute;
      top: -4px;
      left: -4px;
    }
    .count--inline {
      margin-left: var(--space-2);
    }
    .outside {
      position: fixed;
      inset: 0;
      z-index: 60;
      border: none;
      padding: 0;
      background: rgba(6, 26, 64, 0.15);
      cursor: default;
    }
    .panel {
      position: fixed;
      top: 16px;
      right: 16px;
      bottom: 16px;
      z-index: 70;
      width: 380px;
      max-width: calc(100vw - 32px);
      overflow-y: auto;
      box-sizing: border-box;
      padding: var(--space-6);
      border-radius: 16px;
      background: var(--color-prussian);
      color: var(--color-white);
      box-shadow: 0 12px 40px rgba(6, 26, 64, 0.35);
      transform: translateX(calc(100% + 32px));
      visibility: hidden;
      transition:
        transform 0.3s ease,
        visibility 0s linear 0.3s;
    }
    .panel--open {
      transform: translateX(0);
      visibility: visible;
      transition: transform 0.3s ease;
    }
    .hello {
      display: flex;
      align-items: center;
      gap: var(--space-3);
      margin-bottom: var(--space-6);
    }
    .hello div {
      display: flex;
      flex-direction: column;
      flex: 1;
    }
    .hello strong {
      font-size: var(--font-size-lg);
    }
    .hello small,
    .reminders small,
    .readiness p {
      color: #b9c4dc;
    }
    .close {
      width: 32px;
      height: 32px;
      border: none;
      border-radius: var(--radius-full);
      background: #12305f;
      color: var(--color-white);
      display: grid;
      place-items: center;
      cursor: pointer;
    }
    .close svg {
      width: 16px;
      height: 16px;
    }
    .card {
      background: #12305f;
      border-radius: 12px;
    }
    .readiness {
      padding: var(--space-4);
    }
    .readiness__head {
      display: flex;
      justify-content: space-between;
      margin-bottom: var(--space-2);
    }
    .track {
      height: 6px;
      border-radius: var(--radius-full);
      background: #2c4a7c;
      overflow: hidden;
    }
    .fill {
      height: 100%;
      background: var(--color-gold);
    }
    .readiness p {
      margin: var(--space-2) 0 0;
      font-size: var(--font-size-sm);
    }
    h3 {
      display: flex;
      align-items: center;
      margin: var(--space-6) 0 var(--space-3);
      font-size: var(--font-size-md);
      font-weight: 500;
      color: #b9c4dc;
    }
    ul {
      list-style: none;
      margin: 0;
      padding: 0;
      display: flex;
      flex-direction: column;
      gap: var(--space-3);
    }
    .item {
      display: flex;
      align-items: flex-start;
      gap: var(--space-3);
      padding: var(--space-3);
      color: inherit;
      text-decoration: none;
    }
    .item:hover,
    .item:focus-visible {
      background: #1a3b70;
    }
    .icon {
      width: 36px;
      height: 36px;
      border-radius: var(--radius-md);
      display: grid;
      place-items: center;
      flex-shrink: 0;
    }
    .icon--missing {
      background: #3a2f4d;
      color: #f07070;
    }
    .icon--partial,
    .icon--deadline {
      background: #3a3a3f;
      color: var(--color-gold);
    }
    .icon--awaiting {
      background: #2c4a7c;
      color: #8fb4f0;
    }
    .item__text {
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      gap: var(--space-2);
      flex: 1;
    }
    .status {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 2px var(--space-2);
      border-radius: var(--radius-sm);
      font-size: var(--font-size-xs);
      font-weight: 500;
    }
    .status::before {
      content: '';
      width: 6px;
      height: 6px;
      border-radius: var(--radius-full);
      background: currentColor;
    }
    .status--missing {
      background: #3a2f4d;
      color: #f07070;
    }
    .status--partial,
    .status--deadline {
      background: #3a3a3f;
      color: var(--color-gold);
    }
    .status--awaiting {
      background: #2c4a7c;
      color: #8fb4f0;
    }
    .chevron {
      width: 16px;
      height: 16px;
      color: #b9c4dc;
    }
    .reminders li {
      display: flex;
      gap: var(--space-3);
    }
    .reminders svg {
      width: 18px;
      height: 18px;
      color: #b9c4dc;
    }
    .reminders div {
      display: flex;
      flex-direction: column;
    }
    .all {
      display: block;
      margin-top: var(--space-6);
      padding: var(--space-3);
      border: 1px solid #5a6f99;
      border-radius: var(--radius-md);
      color: var(--color-white);
      text-align: center;
      text-decoration: none;
    }
    .all:hover,
    .all:focus-visible {
      background: #12305f;
    }
  `,
  host: { '(document:keydown.escape)': 'hide()' },
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ActionCenter {
  // TODO: używać studentId do pobierania danych po FE-3 / FE-10.2
  readonly studentId = input<number | null>(null);

  protected readonly data = signal<ActionCenterData>(ACTION_CENTER_MOCK);
  protected readonly open = signal(false);

  private readonly toggleRef = viewChild<ElementRef<HTMLButtonElement>>('toggle');
  private readonly closeRef = viewChild<ElementRef<HTMLButtonElement>>('close');

  protected readonly attentionCount = computed(() => this.data().attention.length);
  protected readonly firstName = computed(() => this.data().studentName.split(' ')[0]);
  protected readonly readiness = computed(() => {
    const { requirementsDone, requirementsTotal } = this.data();
    return requirementsTotal ? Math.round((requirementsDone / requirementsTotal) * 100) : 0;
  });
  protected readonly greeting = computed(() => {
    const hour = new Date().getHours();
    if (hour < 12) {
      return 'Good morning';
    }
    if (hour < 18) {
      return 'Good afternoon';
    }
    return 'Good evening';
  });

  protected show(): void {
    this.open.set(true);
    setTimeout(() => this.closeRef()?.nativeElement.focus());
  }

  protected hide(): void {
    if (!this.open()) {
      return;
    }
    this.open.set(false);
    setTimeout(() => this.toggleRef()?.nativeElement.focus());
  }
}