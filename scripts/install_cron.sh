#!/usr/bin/env bash
# Install the two scheduled runs.
#
# TZ=America/New_York is NOT optional. Times are defined in market time; without it, US
# daylight-saving silently shifts both runs by an hour twice a year — and in WIB the EOD
# run would drift across your wake-up time.
#
#   EOD batch   5:30pm ET  = 04:30 WIB next day  — unattended, script only
#   Pre-market  7:30am ET  = 18:30 WIB           — you are normally at the desk for this
#
# The pre-market entry is commented out by default: it is an interactive step you drive
# with /screen premarket. Uncomment it if you want the data pre-fetched before you sit down.

set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UV="$(command -v uv)"
LOGS="$REPO/data/logs"
mkdir -p "$LOGS"

BLOCK=$(cat <<EOF
# --- tradez (managed block, do not edit by hand) ---
TZ=America/New_York
30 17 * * 1-5 cd $REPO && $UV run tradez eod --quiet >> $LOGS/eod.log 2>&1
# 30 7 * * 1-5 cd $REPO && $UV run tradez premarket --quiet >> $LOGS/premarket.log 2>&1
# --- end tradez ---
EOF
)

echo "Will install:"
echo "$BLOCK"
echo

current="$(crontab -l 2>/dev/null || true)"
cleaned="$(printf '%s\n' "$current" | sed '/# --- tradez (managed block/,/# --- end tradez ---/d')"

printf '%s\n%s\n' "$cleaned" "$BLOCK" | sed '/^$/N;/^\n$/D' | crontab -

echo "Installed. Current crontab:"
crontab -l
echo
echo "Logs: $LOGS/"
echo "Reports land in data/reports/, candidate records in data/candidates/."
echo
echo "NOTE: macOS requires cron to have Full Disk Access to write inside your home"
echo "directory under some configurations. If eod.log stays empty, grant"
echo "/usr/sbin/cron Full Disk Access in System Settings > Privacy & Security."
