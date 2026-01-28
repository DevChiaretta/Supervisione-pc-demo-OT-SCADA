# Demo media (screenshot / GIF) – opzionale

Obiettivo: creare una GIF o screenshot della UI per il README senza “rompere” chi vuole solo avviare l’app.

## Opzione A — Manuale (zero dipendenze)
1. Avvia l’app:
   - `python -m uvicorn app.main:app --reload`
2. Apri `http://127.0.0.1:8000/ui/`
3. Fai screenshot (Win+Shift+S su Windows)
4. Salva in `docs/` (se vuoi creare la cartella) e linka nel README.

## Opzione B — Playwright (extras, opzionale)
> Non è incluso in requirements.txt apposta.

1. Installa:
   - `pip install playwright`
   - `playwright install`
2. Crea uno script tipo `scripts/make_screenshot.py` (se vuoi) che:
   - apre `/ui/`
   - aspetta 3s
   - salva PNG

Nota: questa opzione è per “polish” da portfolio, non è necessaria.
