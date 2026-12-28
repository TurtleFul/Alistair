#!/usr/bin/env bash
# Host-side (macOS) fast-iteration script for Alistair KDE Plasma 6 VM in UTM.
# Rebuilds & validates tokens on macOS, syncs to the VM over SSH (127.0.0.1:2222),
# and applies the theme live inside the running Plasma 6 Wayland session!
#
# Usage: ./vm/sync-and-reload.sh [graphite|moss] [--restart-shell] [--open-qa]
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd)"

FLAVOR="graphite"
RESTART_FLAG="none"
OPEN_QA=0

for arg in "$@"; do
  case "$arg" in
    graphite|moss) FLAVOR="$arg" ;;
    --restart-shell) RESTART_FLAG="--restart-shell" ;;
    --open-qa) OPEN_QA=1 ;;
    -h|--help)
      echo "Usage: $0 [graphite|moss] [--restart-shell] [--open-qa]"
      exit 0
      ;;
    *)
      echo "Unknown option: $arg" >&2
      exit 1
      ;;
  esac
done

SSH_OPTS=(-p 2222 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=5)
VM_HOST="alistair@127.0.0.1"

echo "-> [Host] Building & validating Alistair theme..."
python3 "$REPO_ROOT/build/generate.py"
python3 "$REPO_ROOT/build/validate.py"

echo "-> [Host] Checking VM SSH connectivity (127.0.0.1:2222)..."
if ! ssh "${SSH_OPTS[@]}" "$VM_HOST" "echo ok" >/dev/null 2>&1; then
  echo "!! Could not connect to Alistair VM on 127.0.0.1:2222." >&2
  echo "   Make sure 'Alistair Plasma 6 (Minimal)' is running in UTM." >&2
  exit 1
fi

echo "-> [Host -> VM] Syncing repo files to ~/Alistair..."
rsync -az --delete \
  --exclude '.git' \
  --exclude '*.utm' \
  --exclude '*.iso' \
  --exclude '*.qcow2' \
  --exclude '__pycache__' \
  --exclude 'release' \
  -e "ssh ${SSH_OPTS[*]}" \
  "$REPO_ROOT/" "$VM_HOST:~/Alistair/"

echo "-> [VM] Applying Alistair ($FLAVOR) in live Plasma 6 session..."
ssh "${SSH_OPTS[@]}" "$VM_HOST" bash -s -- "$FLAVOR" "$RESTART_FLAG" "$OPEN_QA" <<'REMOTE'
set -euo pipefail
FLAVOR="${1:-graphite}"
RESTART_FLAG="${2:-none}"
OPEN_QA="${3:-0}"

export XDG_RUNTIME_DIR="/run/user/$(id -u)"
export DBUS_SESSION_BUS_ADDRESS="unix:path=${XDG_RUNTIME_DIR}/bus"
LIVE_WL="$(find "$XDG_RUNTIME_DIR" -maxdepth 1 -type s -name 'wayland-[0-9]*' -printf '%f\n' 2>/dev/null | sort | tail -n1 || true)"
export WAYLAND_DISPLAY="${LIVE_WL:-wayland-0}"
export QT_QPA_PLATFORM="wayland"
export XDG_CURRENT_DESKTOP="KDE"
export KDE_FULL_SESSION="true"
export KDE_SESSION_VERSION="6"
export QT_QPA_PLATFORMTHEME="kde"
echo "   (Wayland socket: $WAYLAND_DISPLAY · Desktop: $XDG_CURRENT_DESKTOP)"

chmod +x ~/Alistair/vm/*.sh
if [[ "$RESTART_FLAG" == "--restart-shell" ]]; then
  ~/Alistair/vm/reload.sh "$FLAVOR" --no-build --restart-shell
else
  ~/Alistair/vm/reload.sh "$FLAVOR" --no-build
fi

if [[ "$OPEN_QA" -eq 1 ]]; then
  ~/Alistair/vm/open-qa-apps.sh
fi
REMOTE

echo "✓ Synced & reloaded Alistair ($FLAVOR) inside the live UTM Plasma 6 VM!"
