#!/usr/bin/env bash
# Nagios custom plugin for EcoPack AI (Docker, Container, Health, Memory)
# Exit codes: 0=OK, 1=WARNING, 2=CRITICAL, 3=UNKNOWN

MODE="${1:-health}"
CONTAINER_NAME="ecopack-container"
HEALTH_URL="http://127.0.0.1:8000/health"

case "$MODE" in
  docker)
    if systemctl is-active --quiet docker; then
      echo "OK - Docker service is active"
      exit 0
    else
      echo "CRITICAL - Docker service is not running"
      exit 2
    fi
    ;;

  container)
    STATUS=$(docker inspect -f '{{.State.Running}}' "$CONTAINER_NAME" 2>/dev/null)
    if [ "$STATUS" = "true" ]; then
      echo "OK - Container $CONTAINER_NAME is running"
      exit 0
    else
      echo "CRITICAL - Container $CONTAINER_NAME is not running (status: ${STATUS:-missing})"
      exit 2
    fi
    ;;

  health)
    HTTP_CODE=$(curl -s -o /tmp/ecopack_health.json -w "%{http_code}" --max-time 5 "$HEALTH_URL")
    if [ "$HTTP_CODE" = "200" ] && grep -q '"healthy"' /tmp/ecopack_health.json; then
      echo "OK - EcoPack AI /health returned HTTP 200 (healthy)"
      exit 0
    else
      echo "CRITICAL - EcoPack AI /health failed (HTTP $HTTP_CODE)"
      exit 2
    fi
    ;;

  memory)
    MEM_USED_PCT=$(free | awk '/Mem:/ {printf("%.0f", $3/$2 * 100)}')
    if [ "$MEM_USED_PCT" -ge 90 ]; then
      echo "CRITICAL - Memory usage at ${MEM_USED_PCT}% | mem=${MEM_USED_PCT}%;80;90"
      exit 2
    elif [ "$MEM_USED_PCT" -ge 80 ]; then
      echo "WARNING - Memory usage at ${MEM_USED_PCT}% | mem=${MEM_USED_PCT}%;80;90"
      exit 1
    else
      echo "OK - Memory usage at ${MEM_USED_PCT}% | mem=${MEM_USED_PCT}%;80;90"
      exit 0
    fi
    ;;

  *)
    echo "UNKNOWN - Invalid mode '$MODE'. Use: docker | container | health | memory"
    exit 3
    ;;
esac
