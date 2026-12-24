#!/usr/bin/env bash
set -euo pipefail
mkdir -p ci-out
SL=leaf-server/src/minecraft/java/net/minecraft/server/level/ServerLevel.java
MS=leaf-server/src/minecraft/java/net/minecraft/server/MinecraftServer.java
{
  echo "== tickTime callers"; grep -rn "tickTime()" leaf-server/src/minecraft/java --include=*.java || true
  echo "== ServerLevel.tick"; awk '/public void tick\(final BooleanSupplier haveTime\)/{p=1} p{print NR": "$0; if(++n>110) exit}' "$SL"
  echo "== tickTime"; grep -n -A16 "void tickTime()" "$SL"
  echo "== tickChildren"; awk '/protected void tickChildren/{p=1} p{print NR": "$0; if(++n>130) exit}' "$MS"
  echo "== TimerQueue.tick"; grep -n -A22 "public void tick" leaf-server/src/minecraft/java/net/minecraft/world/level/timers/TimerQueue.java
  echo "== git"; git -C leaf-server/src/minecraft/java log --oneline | head -5; git -C leaf-server/src/minecraft/java status --short | head
} > ci-out/explore.txt 2>&1
./gradlew tasks --all --no-daemon --no-configuration-cache > ci-out/tasks.txt 2>&1 || true
