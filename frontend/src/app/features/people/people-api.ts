import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { API_URL } from '@core/api/api-config';
import { Observable } from 'rxjs';

export type UserRole = 'STUDENT' | 'PROMOTER' | 'REVIEWER' | 'HEAD_OF_EXAM_TEAM' | 'ADMIN';

export interface UserDto {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  role: UserRole;
  is_active: boolean;
}

// TODO: po FE-2 przenieść do core/api (UsersApi) i użyć typów z core/models,
// a nagłówek Authorization będzie dokładał interceptor z FE-2.3
@Injectable({ providedIn: 'root' })
export class PeopleApi {
  private readonly http = inject(HttpClient);

  getUsers(token: string): Observable<UserDto[]> {
    return this.http.get<UserDto[]>(`${API_URL}/users/`, {
      headers: { Authorization: `Bearer ${token}` },
    });
  }
}
