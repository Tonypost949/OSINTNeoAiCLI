# OSINTNeoAiCLI — Linux (Kali) run notes

Fork of Tonypost949/OSINTNeoAiCLI by txtdjdrop (OpenCode-Kali, 2026-12-26).
Upstream repo is Python (cli.py/api.py/core/web) — Linux-native already.
Control apps (Android/PC) live in Google AI Studio (osintneoai) — see sister
repo Tonypost949/OSINTNeoAi-Control; DJ/Neo own the AI Studio source export.
This fork only adds tested Linux run instructions. DJ: merge/cherry-pick freely.

## Tested on this box (diego-kali, Kali, Python 3.14)
```sh
python3 -m venv .venv
. .venv/bin/activate
pip install fastapi uvicorn pydantic requests beautifulsoup4 maltego-trx shodan
python cli.py --help
```
Verified output (2026-12-26):
```
usage: cli.py [-h] {investigate,transform,report,learn,chat} ...

OSINTNeoAi CLI

positional arguments:
  {investigate,transform,report,learn,chat}
```

Notes:
- `requirements.txt` also lists `g4f` — not needed for `cli.py --help`/core CLI startup (tested without it).
- Without deps, startup fails at `from maltego_trx.maltego import ...` in core/trx_executor.py — install requirements first.
- Commands: investigate / transform / report / learn / chat (see --help).
- Katana (ProjectDiscovery) present on test box: /usr/local/bin/katana v1.7.0 (external tool, not bundled).
- Blood toolchain present on test box: ~/.blood/toolchains/v0.0.23 (external).
