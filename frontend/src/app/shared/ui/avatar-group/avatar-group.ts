import { ChangeDetectionStrategy, Component, input } from '@angular/core';
import { Avatar, AvatarState } from '@shared/ui/avatar/avatar';

@Component({
  selector: 'app-avatar-group',
  imports: [Avatar],
  template: `
    <div class="group">
      @for (p of people(); track p.name) {
        <app-avatar [name]="p.name" [state]="p.state ?? 'none'" [size]="size()" />
      }
    </div>
  `,
  styles: `
    .group {
      display: flex;
    }
    .group app-avatar:not(:first-child) {
      margin-left: -8px;
    }
  `,
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class AvatarGroup {
  readonly people = input.required<{ name: string; state?: AvatarState }[]>();
  readonly size = input(28);
}
