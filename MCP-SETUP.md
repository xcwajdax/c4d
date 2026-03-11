# Cinema 4D MCP – konfiguracja w Cursorze

Serwer MCP do integracji Cinema 4D z Cursorem jest już zainstalowany w tym workspace.

## Co zostało zrobione

1. **Sklonowano repozytorium** – `cinema4d-mcp/` w tym folderze
2. **Zainstalowano pakiet** – `pip install -e .` w `cinema4d-mcp`
3. **Poprawiono kompatybilność** – dostosowano `server.py` do aktualnego API MCP (FastMCP: `name` zamiast `title`, `@mcp.custom_route` zamiast `routes`)
4. **Skonfigurowano Cursor** – plik `.cursor/mcp.json` z serwerem `cinema4d`

## Użycie w Cursorze

1. **Zrestartuj Cursora** po pierwszej konfiguracji (zmiany MCP wymagają restartu).
2. Upewnij się, że serwer **Cinema 4D Socket Server** działa:
   - Otwórz Cinema 4D (R2024+).
   - **Extensions → Socket Server Plugin**.
   - W oknie **Socket Server Control** kliknij **Start Server**.
3. W Cursorze w czacie z AI będą dostępne narzędzia MCP Cinema 4D (m.in. `get_scene_info`, `list_objects`, `add_primitive`, `create_camera`, `create_light` itd.).

## Konfiguracja MCP

- **Lokalna dla projektu:** `.cursor/mcp.json` – używana przy otwartym tym workspace.
- Serwer uruchamiany jest przez:  
  `python c:/Users/barto/Documents/Vibe2026/c4d/cinema4d-mcp/main.py`

## Wymagania

- **Cinema 4D** R2024+ (zalecane)
- **Python** 3.10+ (w projekcie użyto 3.14)
- **Plugin C4D:** skopiuj `cinema4d-mcp/c4d_plugin/mcp_server_plugin.pyp` do:
  - Windows: `C:\Users\<USERNAME>\AppData\Roaming\Maxon\Maxon Cinema 4D\plugins\`

## Testowanie

- Test z linii poleceń (serwer wystartuje i będzie czekał na połączenie):
  ```powershell
  cd cinema4d-mcp
  python main.py
  ```
- Test z Cursora: po restarcie Cursora i włączeniu Socket Server w C4D w czacie z AI możesz np. poprosić o „pobierz informacje o scenie” – AI użyje narzędzia `get_scene_info`.

## Źródło

- Repozytorium: [cinema4d-mcp](https://github.com/ttiimmaacc/cinema4d-mcp)
