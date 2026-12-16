#!/bin/bash
# Waits for 04:00-08:00, then runs the five-year test once at low priority. If the Mac sleeps through it, it runs the next night.
cd "$(dirname "$0")"
while :; do h=$(date +%H); [ "$h" -ge 04 ] && [ "$h" -lt 08 ] && break; sleep 60; done
echo "started $(date)" > night_run.log
nice -n 15 /Users/rajesh/Developer/DhanAlgoBackendV2/.venv/bin/python night_run.py > results_night.tmp 2>> night_run.log && mv results_night.tmp results_night.txt
echo "ended $(date) exit $?" >> night_run.log
