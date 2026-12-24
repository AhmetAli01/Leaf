#!/usr/bin/env bash
# run.sh base|fixed|asis
set -euo pipefail
V=$1; mkdir -p ci-out; MC=leaf-server/src/minecraft/java
git diff HEAD --stat > ci-out/applied-files.txt
grep -n "tickTime()" $MC/net/minecraft/server/level/ServerLevel.java $MC/net/minecraft/server/MinecraftServer.java > ci-out/ticktime.txt
./gradlew createLeafclipJar --stacktrace --no-daemon 2>&1 | tee ci-out/build.log | tail -5
sed -i -n '/error:\|BUILD\|FAILED/p' ci-out/build.log
JAR=$(ls leaf-server/build/libs/leaf-leafclip-*.jar | head -1)
python3 ci-temp/server-test.py "$JAR" ci-out/pwt-on true 25571 & A=$!
python3 ci-temp/server-test.py "$JAR" ci-out/pwt-off false 25572 & B=$!
wait $A; wait $B
