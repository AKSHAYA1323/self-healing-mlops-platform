#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
#  self_heal_handler.sh – Nagios Event Handler for MLOps API
#
#  Called by Nagios when the MLOps API health check changes
#  state.  Only acts on HARD CRITICAL to avoid flapping.
#
#  Safety mechanisms:
#    1. Cooldown lockfile  – minimum 60 s between triggers
#    2. Max-retry counter  – max 3 attempts, then alert only
#    3. Detailed logging   – /var/log/mlops_self_heal.log
# ─────────────────────────────────────────────────────────────

set -euo pipefail

# ── Arguments from Nagios ─────────────────────────────────────
SERVICE_STATE="${1:-OK}"          # OK | WARNING | CRITICAL | UNKNOWN
STATE_TYPE="${2:-SOFT}"           # SOFT | HARD
ATTEMPT="${3:-1}"                 # Current check attempt number

# ── Configuration ─────────────────────────────────────────────
LOCKFILE="/tmp/mlops_self_heal.lock"
COUNTER_FILE="/tmp/mlops_self_heal_count"
LOG_FILE="/var/log/mlops_self_heal.log"
COOLDOWN_SECONDS=60
MAX_RETRIES=3
ANSIBLE_PLAYBOOK="/opt/deepVision_crowd_monitor/ansible/playbooks/recover.yml"
ANSIBLE_INVENTORY="/opt/deepVision_crowd_monitor/ansible/inventory.ini"

# ── Logging helper ────────────────────────────────────────────
log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') [EVENT_HANDLER] $*" >> "${LOG_FILE}"
}

# ── Ensure log file exists ────────────────────────────────────
touch "${LOG_FILE}" 2>/dev/null || true

log "Invoked: STATE=${SERVICE_STATE} TYPE=${STATE_TYPE} ATTEMPT=${ATTEMPT}"

# ── Only act on HARD + CRITICAL ───────────────────────────────
if [[ "${SERVICE_STATE}" != "CRITICAL" || "${STATE_TYPE}" != "HARD" ]]; then
    # On recovery, reset the retry counter
    if [[ "${SERVICE_STATE}" == "OK" ]]; then
        rm -f "${COUNTER_FILE}" "${LOCKFILE}" 2>/dev/null || true
        log "Service recovered – counters reset."
    fi
    exit 0
fi

# ── Max-retry check ──────────────────────────────────────────
CURRENT_COUNT=0
if [[ -f "${COUNTER_FILE}" ]]; then
    CURRENT_COUNT=$(cat "${COUNTER_FILE}" 2>/dev/null || echo 0)
fi

if (( CURRENT_COUNT >= MAX_RETRIES )); then
    log "🚨 MAX RETRIES (${MAX_RETRIES}) EXCEEDED – manual intervention required!"
    log "   Suppressing further automatic recovery attempts."
    exit 1
fi

# ── Cooldown check ───────────────────────────────────────────
if [[ -f "${LOCKFILE}" ]]; then
    LOCK_AGE=$(( $(date +%s) - $(stat -c %Y "${LOCKFILE}" 2>/dev/null || echo 0) ))
    if (( LOCK_AGE < COOLDOWN_SECONDS )); then
        log "Cooldown active (${LOCK_AGE}s / ${COOLDOWN_SECONDS}s) – skipping."
        exit 0
    fi
fi

# ── Trigger recovery ─────────────────────────────────────────
touch "${LOCKFILE}"
CURRENT_COUNT=$(( CURRENT_COUNT + 1 ))
echo "${CURRENT_COUNT}" > "${COUNTER_FILE}"

log ">>> Recovery attempt ${CURRENT_COUNT}/${MAX_RETRIES} starting..."

# Trigger Ansible playbook and notify backend API
RECOVERY_SUCCESS=0
if command -v ansible-playbook >/dev/null 2>&1; then
    if ansible-playbook -i "${ANSIBLE_INVENTORY}" "${ANSIBLE_PLAYBOOK}" >> "${LOG_FILE}" 2>&1; then
        RECOVERY_SUCCESS=1
    fi
else
    # Direct docker / API recovery fallback if running in standalone container mode
    log "ansible-playbook CLI not in PATH; triggering backend recovery API..."
    if curl -s -X POST http://127.0.0.1:8000/api/self-healing/recover >> "${LOG_FILE}" 2>&1; then
        RECOVERY_SUCCESS=1
    fi
fi

if [[ "${RECOVERY_SUCCESS}" -eq 1 ]]; then
    log "✅ Recovery attempt ${CURRENT_COUNT} SUCCEEDED."
    rm -f "${COUNTER_FILE}" "${LOCKFILE}" 2>/dev/null || true
else
    log "❌ Recovery attempt ${CURRENT_COUNT} FAILED."
    if (( CURRENT_COUNT >= MAX_RETRIES )); then
        log "🚨 All ${MAX_RETRIES} retries exhausted. ALERTING FOR MANUAL INTERVENTION."
    fi
fi

exit 0

