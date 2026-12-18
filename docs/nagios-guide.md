# Nagios Guide

See [nagios/README.md](../nagios/README.md) and [nagios/monitoring/README.md](../nagios/monitoring/README.md) for full setup and thresholds.

## Custom Plugin Modes (`check_ecopack.sh`)
- `docker` — Verifies `systemctl is-active docker`
- `container` — Verifies `ecopack-container` is running
- `health` — Verifies `GET http://127.0.0.1:8000/health` returns HTTP 200 with `"healthy"`
- `memory` — Checks RAM usage (`WARNING >= 80%`, `CRITICAL >= 90%`)
