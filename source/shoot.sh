#!/bin/bash
set -eu
bash quick.sh
export DK_SHOTS="$(cd ../screenshots && pwd)"
../work/*.app/Contents/MacOS/SkillManager &
pid=$!
for n in {1..115}; do
  if ! kill -0 $pid 2>/dev/null; then wait $pid; exit; fi
  sleep 1
done
kill -TERM $pid
echo "Test timeout"
exit 1
