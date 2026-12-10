#!/usr/bin/env bash
# usage: closer.sh <server_pgid> <tag> <lane logs...>: kill server once every lane log says LANE ... DONE
pg=$1; tag=$2; shift 2
for f in "$@"; do until grep -q "LANE .* DONE" $f 2>/dev/null; do sleep 60; done; done
kill -- -$pg; echo "QUEUE $tag DONE $(date)"
