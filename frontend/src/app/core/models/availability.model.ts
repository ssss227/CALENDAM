/** Przedział dostępności pracownika (/api/availability/). Daty w formacie ISO 8601. */
export interface Availability {
  id: number;
  user: number;
  starts_at: string;
  ends_at: string;
  description: string;
}

/** Dane do utworzenia lub edycji przedziału – `id` i `user` ustawia backend. */
export type AvailabilityInput = Pick<Availability, 'starts_at' | 'ends_at' | 'description'>;
