"""Usage: server-test.py JAR OUTDIR PWT(true|false) PORT. Drives a real server over stdin."""
import pathlib, queue, re, shutil, subprocess, sys, threading, time
jar, out, pwt, port = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(), sys.argv[3], sys.argv[4]
here = pathlib.Path(__file__).resolve().parent
work = out / "server"; work.mkdir(parents=True)
(work / "eula.txt").write_text("eula=true\n")
(work / "server.properties").write_text(
    f"server-port={port}\nonline-mode=false\npause-when-empty-seconds=-1\nlevel-type=minecraft\\:flat\n"
    "view-distance=4\nsimulation-distance=4\nmax-tick-time=60000\nlevel-name=world\nserver-ip=127.0.0.1\n")
(work / "config").mkdir()
(work / "config/leaf-global.yml").write_text(
    f"config-version: '3.0'\nasync:\n  parallel-world-ticking:\n    enabled: {pwt}\n    threads: 4\n")
shutil.copytree(here / "pack", work / "world/datapacks/pwttest")
log = open(out / "console.txt", "w")
CMD = ["java", "-Xmx3G", "--add-modules=jdk.incubator.vector", "-jar", str(jar), "nogui"]
# The first start only writes config/leaf-loader.yml and exits.
subprocess.run(CMD, cwd=work, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, timeout=120)
if (work / "config/leaf-loader.yml").exists(): log.write((work / "config/leaf-loader.yml").read_text() + "\n---- second start\n"); log.flush()
p = subprocess.Popen(CMD, cwd=work,
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
lines, q = [], queue.Queue()
def rd():
    for l in p.stdout:
        lines.append(l); log.write(l); log.flush(); q.put(l)
threading.Thread(target=rd, daemon=True).start()
def wait(rx, t):
    end = time.time() + t
    while time.time() < end:
        try: l = q.get(timeout=1)
        except queue.Empty:
            if p.poll() is not None: return None
            continue
        m = re.search(rx, l)
        if m: return m
    return None
def cmd(c):
    if p.poll() is None:
        log.write(f">>> {c}\n"); p.stdin.write(c + "\n"); p.stdin.flush()
def score(n):
    cmd(f"scoreboard players get {n} pwt"); m = wait(re.escape(n) + r" has (-?\d+)", 20); return int(m[1]) if m else None
def gametime():
    cmd("time query gametime"); m = wait(r"time query gametime.*|(?:game ?time|The time) .*?(\d+)", 20)
    return int(re.findall(r"\d+", m[0])[-1]) if m else None
res = {"pwt": pwt}
res["started"] = bool(wait(r"Done \(", 240))
if res["started"]:
    time.sleep(3)
    # phase 1: self-rescheduling 1t function must run exactly once per tick
    cmd("schedule function pwttest:loop 1t"); time.sleep(2)
    a, ga = score("#loop"), gametime(); time.sleep(10); b, gb = score("#loop"), gametime()
    res["loop_delta"], res["gametime_delta"] = (b - a if None not in (a, b) else None), (gb - ga if None not in (ga, gb) else None)
    # phase 2: cross-dimension scheduled function
    cmd("schedule function pwttest:cross 1t"); time.sleep(12)
    res["cross_runs"] = score("#cross")
    # phase 3: each command from the reports in its own scheduled function
    cmd("execute in minecraft:the_nether run setblock 100 80 100 minecraft:stone")
    cmd('execute in minecraft:the_nether positioned 100 90 100 run summon minecraft:armor_stand ~ ~ ~ {Tags:["pwt2"],NoGravity:1b}')
    time.sleep(1)
    for n in ("summon", "fill", "kill"): cmd(f"schedule function pwttest:one_{n} 1t")
    time.sleep(2)
    for n in ("summon", "fill", "kill"): res[f"{n}_ok"] = score("#" + n)
    # phase 4: tick freeze must still stop game time and scheduled functions
    cmd("tick freeze"); time.sleep(1)
    a, ga = score("#loop"), gametime(); time.sleep(3); b, gb = score("#loop"), gametime()
    res["frozen_loop_delta"], res["frozen_gametime_delta"] = b - a, gb - ga
    cmd("tick unfreeze"); time.sleep(1)
    res["alive_before_stop"] = p.poll() is None
    cmd("stop")
try: res["exit"] = p.wait(60)
except subprocess.TimeoutExpired: p.kill(); res["exit"] = "killed after 60s"
txt = "".join(lines)
res["thread_check_failures"] = len(re.findall(r"Thread failed main thread check", txt))
res["failed_function_logs"] = len(re.findall(r"Failed to execute function", txt))
res["crash_reports"] = len(list(work.glob("crash-reports/*")))
summary = "\n".join(f"{k}: {v}" for k, v in res.items())
(out / "summary.txt").write_text(summary + "\n"); print(summary)
shutil.rmtree(work)
