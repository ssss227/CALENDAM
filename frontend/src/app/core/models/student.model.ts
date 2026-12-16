import { User } from './user.model';

/** Profil studenta (/api/students/). Pola poza `id` i `user` są jeszcze ustalane z backendem. */
export interface Student {
  id: number;
  user: User;
  index_number?: string;
  field_of_study?: string;
  faculty?: string;
  created_at: string;
  updated_at: string;
}
