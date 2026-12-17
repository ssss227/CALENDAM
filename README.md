# CALENDAM - Diploma Exam Scheduling System

## Uruchomienie lokalne

1. Skopiuj `.env.example` do `.env`.
2. Ustaw własne `SECRET_KEY` i `POSTGRES_PASSWORD` w `.env`.
3. Uruchom kontenery i zastosuj migracje:

   ```bash
   docker compose up --build -d
   docker compose exec web python manage.py migrate
   ```

4. Uruchom testy:

   ```bash
   docker compose exec web python manage.py test
   ```

Swagger UI jest dostępny pod `http://localhost:8000/api/docs/`, a schemat OpenAPI
pod `http://localhost:8000/api/schema/`.
API obejmuje konta, użytkowników, studentów, dokumenty, dostępność, planowanie
i listę powiadomień.

## Studenci i dokumenty

Administrator zarządza profilami studentów przez `GET/POST /api/students/` i
`GET/PATCH/DELETE /api/students/{id}/`. DELETE dezaktywuje powiązane konto,
zachowując profil i historię. Profil jest powiązany z kontem użytkownika o
roli `STUDENT`; przechowuje numer indeksu, kierunek, wydział i informacje o
egzaminie. Student odczytuje własny profil przez `GET /api/students/me/`.

Administrator zarządza definicjami wymaganych dokumentów przez
`GET/POST /api/documents/` i `GET/PATCH /api/documents/{id}/`. Przypisuje
dokumenty studentom i aktualizuje ich statusy przez
`GET/POST /api/documents/assignments/` oraz
`GET/PATCH /api/documents/assignments/{id}/`. Student widzi checklistę przez
`GET /api/documents/me/`; wymagany, nieprzypisany dokument jest prezentowany ze
statusem `MISSING`. API nie przyjmuje ani nie przechowuje plików.

## JWT i przykładowe żądania

Zaloguj się, używając konta utworzonego przez administratora. API nie udostępnia
publicznej rejestracji:

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"<username>","password":"<password>"}'
```

Odpowiedź zawiera `access` i `refresh`. Dla chronionych endpointów przekaż token
`access` w nagłówku:

```json
{"access":"<access-token>","refresh":"<refresh-token>"}
```

```bash
curl http://localhost:8000/api/auth/me/ \
  -H 'Authorization: Bearer <access-token>'
```

Odświeżenie tokenu:

```bash
curl -X POST http://localhost:8000/api/auth/refresh/ \
  -H 'Content-Type: application/json' \
  -d '{"refresh":"<refresh-token>"}'
```

Wylogowanie wymaga tokenu Bearer i unieważnia refresh token:

```bash
curl -X POST http://localhost:8000/api/auth/logout/ \
  -H 'Authorization: Bearer <access-token>' \
  -H 'Content-Type: application/json' \
  -d '{"refresh":"<refresh-token>"}'
```

Endpointy logowania, odświeżania i dokumentacji są publiczne. Pozostałe
endpointy API wymagają JWT: brak lub niepoprawny token zwraca `401`, a brak
wymaganej roli `403`.

Zarządzanie użytkownikami wymaga roli administratora:

```bash
curl http://localhost:8000/api/users/ \
  -H 'Authorization: Bearer <admin-access-token>'
```

Tworzenie odbywa się przez `POST /api/users/`, pobieranie i edycja przez
`GET/PATCH /api/users/{id}/`. Hasło jest wymagane przy tworzeniu, opcjonalne
przy zmianie i nigdy nie jest zwracane. Konta dezaktywuje się przez
`PATCH {"is_active": false}`.

Przykład utworzenia konta:

```bash
curl -X POST http://localhost:8000/api/users/ \
  -H 'Authorization: Bearer <admin-access-token>' \
  -H 'Content-Type: application/json' \
  -d '{"username":"student1","email":"student1@example.com","role":"STUDENT","password":"<initial-password>"}'
```

`CORS_ALLOWED_ORIGINS` w `.env` musi zawierać dokładny origin frontendu
(schemat, host i port; bez ścieżki). `.env.example` pokazuje typowe porty
developerskie `3000` i `5173`; dostosuj je do faktycznego adresu frontendu.

## Powiadomienia e-mail

Po zatwierdzeniu propozycji terminu system zapisuje powiadomienie dla studenta
i uczestników egzaminu, a po zatwierdzeniu transakcji wysyła im e-mail. Status
wysyłki (`pending`, `sent` lub `failed`) i opis błędu są przechowywane w historii.
Zalogowany użytkownik pobiera wyłącznie własne wpisy przez
`GET /api/notifications/`.

Lokalnie `EMAIL_BACKEND` domyślnie używa backendu konsolowego Django — treść
wiadomości widać w logach kontenera backendu:

```bash
docker compose logs -f web
```

Do wysyłania prawdziwych e-maili ustaw w `.env` backend SMTP, `EMAIL_HOST`,
`EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS` i
`DEFAULT_FROM_EMAIL`. Nie dodawaj prawdziwych danych dostępowych do repozytorium.

## User role contract

The supervisor role is stored and sent by the API using the stable code
`PROMOTER`. `Supervisor` is its display name only; the database role value is
not being renamed.
