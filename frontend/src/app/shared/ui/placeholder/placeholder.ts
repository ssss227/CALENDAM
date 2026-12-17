import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { ActivatedRoute } from '@angular/router';

@Component({
  selector: 'app-placeholder',
  template: `
    <h1>{{ title }}</h1>
    <p>TODO</p>
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Placeholder {
  protected readonly title: string = inject(ActivatedRoute).snapshot.data['title'] ?? 'Page';
}
