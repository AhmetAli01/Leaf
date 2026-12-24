#!/usr/bin/env bash
# run.sh base|fixed|asis
set -euo pipefail
V=$1; mkdir -p ci-out; MC=leaf-server/src/minecraft/java
if [ "$V" = fixed ]; then
  python3 ci-temp/apply-fix.py "$MC"
  H=$(git -C "$MC" log --format='%H %s' file..HEAD | awk '/SparklyPaper: Parallel world ticking$/{print $1}')
  git -C "$MC" add net/minecraft/server/level/ServerLevel.java net/minecraft/server/MinecraftServer.java
  git -C "$MC" commit -q --fixup "$H"
  git -C "$MC" -c sequence.editor=: rebase -q -i --autosquash file
  ./gradlew rebuildMinecraftFeaturePatches --stacktrace --no-daemon 2>&1 | tail -30
  git diff HEAD --stat -- leaf-server > ci-out/patch-stat.txt
  git diff HEAD --binary -- leaf-server/minecraft-patches > ci-out/patches.diff
fi
./gradlew createLeafclipJar --stacktrace --no-daemon 2>&1 | tee ci-out/build.log | tail -5
sed -i -n '/error:\|BUILD\|FAILED/p' ci-out/build.log
JAR=$(ls leaf-server/build/libs/leaf-leafclip-*.jar | head -1)
python3 ci-temp/server-test.py "$JAR" ci-out/pwt-on true 25571 & A=$!
python3 ci-temp/server-test.py "$JAR" ci-out/pwt-off false 25572 & B=$!
wait $A; wait $B
