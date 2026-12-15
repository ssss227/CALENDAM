import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { API_URL } from '@core/api/api-config';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet],
  templateUrl: './app.html',
  styleUrl: './app.scss',
})
export class App {
  protected readonly apiUrl = API_URL;
}
