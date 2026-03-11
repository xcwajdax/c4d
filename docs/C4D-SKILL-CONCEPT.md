# Koncepcja: Skill Cursora z nagrania akcji w Cinema 4D

## Cel

Tworzenie skilli Cursora do obsługi Cinema 4D poprzez:

1. **Pokazywanie „na żywo”** – użytkownik wykonuje w C4D serię operacji (kliknięcia, wybór obiektów, edycja parametrów).
2. **Rejestracja** – system zapisuje, co zostało kliknięte, wybrane, edytowane oraz kolejność akcji.
3. **Analiza w Cursorze** – AI analizuje log: typy akcji, obiekty, parametry, kolejność.
4. **Generowanie skilla** – Cursor pisze plan / SKILL.md opisujący workflow z ewentualnymi poprawkami i mapowaniem na narzędzia MCP.

---

## Przepływ (high-level)

```
[Cinema 4D]  →  rejestracja akcji  →  log (plik / MCP)
       ↑                                    ↓
   użytkownik                          [Cursor]
   wykonuje workflow                         ↓
                                       analiza logu
                                            ↓
                                       SKILL.md + poprawki
```

---

## Komponenty do zbudowania

### 1. Rejestrator akcji w Cinema 4D

**Gdzie:** plugin C4D (rozszerzenie `mcp_server_plugin.pyp` lub osobny plugin).

**Co rejestrować (minimalnie):**

| Typ zdarzenia      | Przykład                    | Dane do zapisania                                      |
|--------------------|-----------------------------|--------------------------------------------------------|
| Wykonanie komendy  | Menu: Create → Object → Cube| `command_id`, `command_name`, ewentualnie kontekst      |
| Zmiana zaznaczenia | Wybór obiektu w OM         | Lista nazw/GUID obiektów, aktywny obiekt              |
| Zmiana parametru   | Attribute Manager           | Obiekt (nazwa/id), nazwa parametru, stara/nowa wartość|
| Czas / kolejność   | –                           | Timestamp lub indeks sekwencji                         |

**Implementacja (kierunek):**

- W C4D Python API: nasłuch na wiadomości (`MessageData`, `MSG_MENU_SELECTED`, `EVMSG_CHANGE`, wywołania `ExecuteDocument` itd.).
- Bufor w pamięci (np. ostatnie 200–500 zdarzeń) + opcja „Export log” zapisująca do pliku w workspace (np. `.cursor/c4d-action-log.json`).
- Alternatywa: komenda MCP `get_action_log` – plugin na żądanie zwraca ostatnie N zdarzeń (wymaga rozszerzenia protokołu socket).

**Format logu (propozycja):**

Log UI (akcje użytkownika w C4D) – nagłówek:
- `version`, `source: "cinema4d-ui"`, `recorded_at`, `scene_name`, `fps`, `events[]`.

Typy zdarzeń w `events`:
- **ui_command** – `action`: `create_object` | `delete_object` | `reparent_object` | `reorder_siblings` | `rename_object` | `visibility_change`; pola: `guid`, `object_name`, `time`, `frame`, `details`.
- **selection** – `active_guid`, `active_name`, `guids[]`, `names[]` (oraz wstecz: `active`, `objects`); `time`, `frame`.
- **param** – zmiana transformu: `object_guid`, `object_name`, `param`: `"position"` | `"rotation"` | `"scale"`, `old`, `new` (wektory [x,y,z]), `time`, `frame`.
- **time_change** – zmiana czasu odtwarzania: `old_frame`, `new_frame`, `play_state` (`"playing"` | `"stopped"`), `time`.
- **keyframe** – animacja: `action`: `keyframe_add` | `keyframe_delete`; `object_guid`, `object_name`, `param` (`position` | `rotation` | `scale`), `frame` (numer klatki keyframe’a), `time`.

```json
{
  "version": 1,
  "source": "cinema4d-ui",
  "recorded_at": "2026-03-02T12:00:00Z",
  "scene_name": "Scene.c4d",
  "fps": 30,
  "events": [
    { "t": 0, "type": "ui_command", "action": "create_object", "guid": "...", "object_name": "Cube", "time": "...", "frame": 0, "details": {} },
    { "t": 1, "type": "selection", "active_guid": "...", "active_name": "Cube", "guids": ["..."], "names": ["Cube"], "active": "Cube", "objects": ["Cube"], "time": "...", "frame": 0 },
    { "t": 2, "type": "param", "object_guid": "...", "object_name": "Cube", "param": "position", "old": [0,0,0], "new": [100,0,0], "time": "...", "frame": 0 },
    { "t": 3, "type": "time_change", "old_frame": 0, "new_frame": 10, "play_state": "playing", "time": "..." },
    { "t": 4, "type": "keyframe", "action": "keyframe_add", "object_guid": "...", "object_name": "Cube", "param": "position", "frame": 15, "time": "..." }
  ]
}
```

Log komend MCP: `source: "cinema4d"`, zdarzenia `type: "command"` itd. – bez zmian.

---

### 2. Dostęp do logu w Cursorze

**Opcje:**

- **A) Plik w workspace**  
  Plugin zapisuje log do np. `.cursor/c4d-action-log.json`. Użytkownik w Cursorze: „Na podstawie `.cursor/c4d-action-log.json` stwórz skilla”. AI czyta plik i analizuje.

- **B) Narzędzie MCP**  
  Serwer MCP (Python) wywołuje komendę do C4D: `get_action_log` (limit, opcjonalnie od timestamp). Plugin zwraca JSON. W Cursorze: „Pobierz ostatnie akcje z C4D i na tej podstawie napisz skilla”. AI wywołuje `get_action_log` i na podstawie odpowiedzi generuje skill.

- **C) Oba**  
  Domyślnie zapis do pliku; opcjonalnie MCP do podglądu „na żywo” bez eksportu.

---

### 3. Analiza w Cursorze i generowanie skilla

**Meta-skill** (np. `c4d-workflow-from-log` w `.cursor/skills/`):

- **Trigger:** użytkownik podaje ścieżkę do logu C4D lub prosi o „pobranie logu z C4D i stworzenie skilla”.
- **Kroki dla AI:**
  1. Wczytać log (plik lub wynik MCP).
  2. Zinterpretować sekwencję: które komendy, na jakich obiektach, jakie parametry.
  3. Pogrupować w logiczne kroki (np. „Utworzenie siatki obiektów”, „Dodanie efektora”, „Ustawienie materiału”).
  4. Zmapować na dostępne narzędzia MCP (np. `add_primitive`, `create_mograph_cloner`, `apply_material`).
  5. Wygenerować SKILL.md (opis workflow, kiedy skill ma być używany, kroki krok-po-kroku).
  6. Zaproponować poprawki: uproszczenia, dobre praktyki, typowe błędy.

**Struktura wyjściowego skilla:**

- `name`, `description` (z triggerami po polsku/angielsku).
- Sekcja „Workflow” – kolejność operacji jak w C4D.
- Sekcja „Mapowanie na MCP” – które narzędzia MCP odpowiadają za które kroki.
- Opcjonalnie: szablony parametrów, przykłady, uwagi (np. kiedy użyć GUID zamiast nazwy).

---

## Kolejność wdrożenia (propozycja)

1. **Format logu** – ustalić i udokumentować JSON (np. w tym pliku lub w `reference.md` skilla).
2. **Eksport do pliku w pluginie C4D** – minimalna wersja: przycisk „Export action log” w oknie Socket Server (lub osobne okno) zapisuje bufor do wybranego pliku (np. `.cursor/c4d-action-log.json`). Na początek można logować tylko **komendy wysyłane z MCP** (już są po stronie Pythona), żeby nie czekać na pełne message hooki w C4D.
3. **Meta-skill w Cursorze** – skill „analiza logu C4D → SKILL.md”; na wejściu: ścieżka do pliku logu (lub później MCP).
4. **Pełny rejestrator w C4D** – message hooki w pluginie dla akcji użytkownika (menu, zaznaczenie, Attribute Manager); rozszerzenie bufora i eksportu.

---

## Zależności

- **Cinema 4D** R2024+ (obecny plugin).
- **Cursor** z MCP Cinema 4D (już skonfigurowany).
- **create-skill** – wykorzystanie wytycznych z `~/.cursor/skills-cursor/create-skill/SKILL.md` przy generowaniu SKILL.md.

---

## Pliki w projekcie

| Element                    | Lokalizacja (propozycja)           |
|---------------------------|------------------------------------|
| Koncepcja (ten dokument)  | `docs/C4D-SKILL-CONCEPT.md`        |
| Meta-skill (analiza logu) | `.cursor/skills/c4d-workflow-from-log/SKILL.md` |
| Przykładowy log           | `.cursor/c4d-action-log.example.json` (wzór formatu) |
| Rozszerzenie pluginu C4D  | `cinema4d-mcp/c4d_plugin/` (rejestrator + eksport) |

Po zatwierdzeniu koncepcji kolejny krok to implementacja eksportu logu (z MCP lub z pluginu) oraz pierwsza wersja meta-skilla.
