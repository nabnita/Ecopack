# Nagios Monitoring & Alerting Overview

## Monitored Metrics & Thresholds
| Service | Warning | Critical |
| :--- | :--- | :--- |
| CPU Load | `5.0, 4.0, 3.0` | `10.0, 8.0, 6.0` |
| Root Disk | `< 20%` free | `< 10%` free |
| Memory Usage | `>= 80%` | `>= 90%` |
| Docker Service | — | Service inactive |
| `ecopack-container` | — | Container stopped/missing |
| `/health` Endpoint | — | Non-200 or missing `"healthy"` |

## Security Note
Do **not** open port `80` publicly in AWS Security Group. Access the Nagios web UI securely via SSH port forwarding:
```bash
ssh -L 8080:localhost:80 ubuntu@23.22.231.111
```
Then open `http://localhost:8080/nagios4` in your local browser and log in with `nagiosadmin`.
