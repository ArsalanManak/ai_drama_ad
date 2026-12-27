#!/bin/sh
set -eu
umask 077
cd "${BACKUP_DIR:-/backups}"
dump() {
    stage=$(mktemp -d ./stage.XXXXXXXX)
    name="drama-$(date -u +%Y%m%dT%H%M%SZ)-${stage##*.}"
    trap 'rm -f "$stage/db"; rmdir "$stage"' EXIT
    pg_dump -Fc --file="$stage/db" --exclude-table-data=drama.documents --exclude-table-data=drama.index_state
    pg_restore --list "$stage/db" >/dev/null
    mv "$stage/db" "$name.dump"
    rmdir "$stage"
    trap - EXIT
    echo "$name.dump"
}
dump
while [ "${1:-}" = daily ]; do
    sleep 86400
    dump
done
