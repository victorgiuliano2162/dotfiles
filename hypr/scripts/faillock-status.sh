#!/usr/bin/env sh
USER_NAME="${USER:-$(id -un)}"

# Modo opcional de teste/preview sem precisar bloquear a conta real:
# Ex.: FAILLOCK_TEST_UNTIL=$(( $(date +%s) + 15 )) hyprlock
if [ -n "${FAILLOCK_TEST_UNTIL:-}" ]; then
    now=$(date +%s)
    rem=$(( FAILLOCK_TEST_UNTIL - now ))
    if [ "$rem" -gt 0 ]; then
        if [ "$rem" -ge 3600 ]; then
            printf '󰌾 Bloqueado por excesso de tentativas\nTente novamente em %02d:%02d:%02d\n' $((rem / 3600)) $(((rem % 3600) / 60)) $((rem % 60))
        else
            printf '󰌾 Bloqueado por excesso de tentativas\nTente novamente em %02d:%02d\n' $((rem / 60)) $((rem % 60))
        fi
    fi
    exit 0
fi

# Caminho rápido (0 subprocessos) quando não há falhas registradas
if [ ! -s "/run/faillock/$USER_NAME" ] && [ ! -s "/var/run/faillock/$USER_NAME" ]; then
    exit 0
fi

# Lê deny e unlock_time ativos de /etc/security/faillock.conf (padrões PAM: deny=3, unlock_time=600)
eval "$(awk '
    BEGIN { deny = 3; unlock_time = 600 }
    /^[[:space:]]*deny[[:space:]]*=/ {
        val = $0
        sub(/^[^=]*=[[:space:]]*/, "", val)
        sub(/[[:space:]#].*$/, "", val)
        deny = val + 0
    }
    /^[[:space:]]*unlock_time[[:space:]]*=/ {
        val = $0
        sub(/^[^=]*=[[:space:]]*/, "", val)
        sub(/[[:space:]#].*$/, "", val)
        if (val == "never" || val == "0") unlock_time = 0
        else unlock_time = val + 0
    }
    END { printf "DENY=%d\nUNLOCK_TIME=%d\n", deny, unlock_time }
' /etc/security/faillock.conf 2>/dev/null)"

# Se deny <= 0, o bloqueio está desativado
[ "${DENY:-3}" -le 0 ] && exit 0

# Conta falhas válidas (coluna final == "V") e obtém o timestamp mais recente via faillock
eval "$(LC_ALL=C faillock --user "$USER_NAME" 2>/dev/null | awk '
    /^[0-9]{4}-[0-9]{2}-[0-9]{2}[[:space:]]+[0-9]{2}:[0-9]{2}:[0-9]{2}/ && $NF == "V" {
        count++
        ts = $1 " " $2
        if (ts > latest) latest = ts
    }
    END { printf "VALID_COUNT=%d\nLATEST_TS=\"%s\"\n", count + 0, latest }
')"

[ "${VALID_COUNT:-0}" -lt "$DENY" ] && exit 0

if [ "${UNLOCK_TIME:-600}" -eq 0 ]; then
    printf '󰌾 Bloqueado por excesso de tentativas\nDesbloqueio manual necessário\n'
    exit 0
fi

[ -z "${LATEST_TS:-}" ] && exit 0
latest_epoch=$(date -d "$LATEST_TS" +%s 2>/dev/null) || exit 0
now_epoch=$(date +%s)
rem=$(( latest_epoch + UNLOCK_TIME - now_epoch ))

if [ "$rem" -gt 0 ]; then
    if [ "$rem" -ge 3600 ]; then
        printf '󰌾 Bloqueado por excesso de tentativas\nTente novamente em %02d:%02d:%02d\n' $((rem / 3600)) $(((rem % 3600) / 60)) $((rem % 60))
    else
        printf '󰌾 Bloqueado por excesso de tentativas\nTente novamente em %02d:%02d\n' $((rem / 60)) $((rem % 60))
    fi
fi
