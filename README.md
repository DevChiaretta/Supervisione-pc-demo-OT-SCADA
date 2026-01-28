# Supervisione PC – Demo (OT/SCADA)

Mini progetto “portfolio-ready” che simula un PLC (fake) e lo espone come **snapshot OT/SCADA** via API REST, con una **UI web statica** stile control-room e un endpoint **/metrics** per osservabilità base.

> Stack: Python + FastAPI + UI vanilla (HTML/CSS/JS).  
> Obiettivo: demo credibile, repo pulito, avvio semplice, niente overengineering.

---

## 🚀 Features

- **Fake PLC Service** (thread interno)
  - `value` (counter), `timestamp` ISO 8601, `quality: INIT|OK|BAD`, `error`
  - errore simulato ogni N cicli (configurabile) **senza crash**
  - thread-safe snapshot + contatori
- **API REST**
  - `GET /health`
  - `GET /plc/snapshot`
  - `POST /plc/reset-error`
  - `POST /plc/start` / `POST /plc/stop` (utili per demo)
- **Observability**
  - `GET /metrics` (JSON utile per portfolio)
- **UI /ui/**
  - card stato con semaforo (INIT/OK/BAD)
  - value/timestamp/last error
  - sezione metrics
  - pulsante reset error
  - polling snapshot 1s, metrics 2s
  - gestisce backend offline

---

## 🧱 Architettura (ASCII)

```text
             ┌───────────────────────────────┐
             │           Browser UI           │
             │  /ui/ (HTML/CSS/JS vanilla)    │
             └───────────────┬───────────────┘
                             │ fetch()
                             v
┌────────────────────────────────────────────────────┐
│                     FastAPI                        │
│  /health     /plc/* routes      /metrics           │
│  StaticFiles mount: /ui/                            │
└───────────────┬────────────────────────────────────┘
                │ uses app.state.plc_service
                v
┌────────────────────────────────────────────────────┐
│                FakePlcService (thread)             │
│  - snapshot (lock)                                 │
│  - counters/metrics (lock)                          │
│  - error simulation every N cycles                  │
└────────────────────────────────────────────────────┘
