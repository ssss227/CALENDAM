/** Powiadomienie użytkownika (/api/notifications/). Nazwa inna niż w backendzie, bo `Notification` to wbudowany typ przeglądarki. */
export interface AppNotification {
  id: number;
  message: string;
  type: string;
  created_at: string;
  sending_status: string;
  sent_at: string | null;
  read_at: string | null;
}
