import pathlib, sys
root = pathlib.Path(sys.argv[1])
def sub(f, old, new):
    p = root / f; s = p.read_text(); assert s.count(old) == 1, (f, s.count(old)); p.write_text(s.replace(old, new))
C = "SparklyPaper - parallel world ticking - Run scheduled functions on the main thread"
PWT = "org.dreeam.leaf.config.modules.async.SparklyPaperParallelWorldTicking.enabled"
SL = "net/minecraft/server/level/ServerLevel.java"
sub(SL, "        if (runs) {\n            this.tickTime();\n        }\n",
    f"        if (runs && !{PWT}) {{ // Leaf - {C}\n            this.tickTime();\n        }}\n")
sub(SL, "    protected void tickTime() {\n", f"    public void tickTime() {{ // Leaf - {C} - protected -> public\n")
sub("net/minecraft/server/MinecraftServer.java",
    "        // Leaf end - SparklyPaper - parallel world ticking - Submit heaviest worlds first when worlds exceed PWT threads\n        try {\n",
    "        // Leaf end - SparklyPaper - parallel world ticking - Submit heaviest worlds first when worlds exceed PWT threads\n"
    f"        // Leaf start - {C}\n"
    "        // Scheduled functions can access any world, so they have to run before the worlds start ticking in parallel\n"
    "        if (parallelWorldTicking && this.tickRateManager.runsNormally()) {\n"
    "            for (final ServerLevel level : this.getAllLevels()) {\n"
    "                level.tickTime();\n"
    "            }\n"
    "        }\n"
    f"        // Leaf end - {C}\n"
    "        try {\n")
