/** Dane wysyłane do POST /api/auth/login/ (SimpleJWT loguje po username). */
export interface LoginRequest {
  username: string;
  password: string;
}

/** Para tokenów zwracana przez /api/auth/login/. */
export interface TokenPair {
  access: string;
  refresh: string;
}

/** Odpowiedź /api/auth/refresh/ – przy rotacji tokenów zawiera też nowy refresh. */
export interface RefreshResponse {
  access: string;
  refresh?: string;
}
