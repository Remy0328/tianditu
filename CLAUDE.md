# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Run API test (requires .env with TIANDITU_KEY)
uv run python test_api.py

# Run examples
uv run python -m tianditu.examples

# Install dependencies
uv sync

# Add dependency
uv add <package>

# Run all tests (when pytest is configured)
uv run pytest
uv run pytest tests/ -v          # single test file
uv run pytest tests/ -k "poi"   # filter by keyword

# Type check
uv run pyright src/

# Lint & format
uv run ruff check src/
uv run ruff format src/
```

## Project Structure

```
src/
└── tianditu/           # Python package (src layout)
    ├── __init__.py     # Package entry, version 1.0.0
    ├── client.py       # TiandituClient — unified facade
    ├── geocoder.py     # Geocoder — geocoding v1
    ├── reverse_geocoder.py  # ReverseGeocoder — reverse geocoding v1
    ├── poi_search.py   # POISearch — POI search v2
    ├── administrative.py   # Administrative — district query v2
    ├── bus_route.py    # BusRoute —公交/地铁规划
    ├── drive_route.py  # DriveRoute —驾车规划 (XML response)
    ├── static_map.py   # StaticMap —静态地图 URL 生成 (no HTTP call)
    └── examples.py     # Usage examples
├── pyproject.toml      # uv: deps (requests, python-dotenv)
├── test_api.py         # Integration test suite
├── .env                # TIANDITU_KEY (gitignored)
└── README.md
```

## Architecture

**Pattern**: Service classes + unified client facade. Each module wraps one Tianditu HTTP API endpoint. Services are initialized with `key`, `timeout`, `retry` and share no base class. All API calls go through `requests.Session()`.

**TiandituClient** (`client.py`) instantiates all 7 services and proxies methods — use for simple scripts; instantiate individual modules for fine-grained control.

## Verified API Status (2026-06-03)

**All 7 modules work**. Verified against live Tianditu API with a valid key. Known quirks:

| Module | Known Behavior |
|--------|---------------|
| Geocoder | Uses `ds` (JSON string) param, status "0" = success |
| ReverseGeocoder | Uses `postStr` + `type=geocode` params, status "0" = success |
| POISearch | Uses `postStr` + `type=query`. queryType are **integers** (1, 2, 3, 10, 12, 13, 14), not strings. Nearby uses `pointLonlat`/`queryRadius` fields. Normal search requires `mapBound`. v2/search does not return `status:"0"` — success means `"pois"` key exists. |
| Administrative | v2 endpoint, status 200 = success, not "0" |
| BusRoute | URL is `/transit` not `/bus`. Params: `type=busline`, JSON keys are **all lowercase** (startposition, endposition, linetype). |
| DriveRoute | Returns XML (not JSON). Parsed by `_parse_drive_result()` regex. XML uses `<result>`/`<routes count='N'>`/`<item id='N'>` structure. |
| StaticMap | URL builder only, no HTTP call. Uses urllib encoding. |

## Known API Pitfalls

1. **No custom User-Agent**. Setting `User-Agent: Mozilla/5.0` causes Tianditu to return **403 "权限类型错误"** (code 301018). Use `requests` default UA.
2. **`ensure_ascii` & separators**. `json.dumps()` defaults to `\uXXXX` encoding and spaces. POI search's `postStr` needs `separators=(",",":")` and `ensure_ascii=False`.
3. **Mixed protocol**. All base URLs are `http://` — `https://` may not be supported.
4. **Error handling** uses `print()` throughout instead of `logging`. Not suitable for production without changes.
5. **No tests** exist yet (beyond `test_api.py`).
