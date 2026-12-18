import { HttpClient } from '@angular/common/http';
import { inject, Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import { Availability } from '@core/models';
import { API_URL } from './api-config';

/** Dostępność pracowników (/api/availability/). */
@Injectable({ providedIn: 'root' })
export class AvailabilityApi {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = `${API_URL}/availability`;

  /** Przedziały wszystkich pracowników – tylko administrator. */
  getAll(): Observable<Availability[]> {
    return this.http.get<Availability[]>(`${this.baseUrl}/all/`);
  }

  /** Przedziały zalogowanego pracownika (przyda się w FE-7). */
  getMine(): Observable<Availability[]> {
    return this.http.get<Availability[]>(`${this.baseUrl}/`);
  }
}
