import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

mode = sys.argv[1]
observer = Path(__file__).resolve().parent
marker = "private_option2isolatedprobe1234"
env = dict(os.environ, HOMEASSISTANT_URL="http://127.0.0.1:8123", HOMEASSISTANT_TOKEN="fixture",
           HA_MCP_DISABLE_UPDATE_CHECK="1", PYTHONPATH=str(observer))
ansi = re.compile(r"\x1b\[[0-9;]*[mK]")
matrix = {}
for level in ("default", "DEBUG"):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        env.pop("LOG_LEVEL",None)
        if level != "default" and mode != "app":
            env["LOG_LEVEL"] = level
        if mode == "standalone":
            cmd = [".venv/bin/ha-mcp"]
        else:
            cmd = ["docker","run","--rm","--name","logging-"+level.lower(),"-i","--add-host","supervisor:127.0.0.1",
                   "-v",f"{observer}:/study:ro","-e","PYTHONPATH=/study","-e","HA_MCP_DISABLE_UPDATE_CHECK",
                   "-e","HOMEASSISTANT_URL","-e","HOMEASSISTANT_TOKEN","-e","LOG_LEVEL"]
            if mode == "app":
                (root/"options.json").write_text(json.dumps({"secret_path":"/"+marker}))
                if level != "default":
                    (root/"feature_flags.json").write_text(json.dumps({"log_level":level}))
                cmd += ["-v",f"{root}:/data","-e","SUPERVISOR_TOKEN=local-test"]
            cmd += ["log-study"]
        with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
            p = subprocess.Popen(cmd, env=env, stdin=subprocess.PIPE, stdout=out,stderr=err,text=True)
            try:
                if mode != "app":
                    p.stdin.write(json.dumps({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"comparison","version":"1"}}})+"\n")
                    p.stdin.flush()
                for _ in range(120):
                    time.sleep(1)
                    streams = [ansi.sub("",os.pread(f.fileno(),2_000_000,0).decode(errors="replace")) for f in (out,err)]
                    all_logs = "\n".join(streams)
                    probe = re.search(r'^LOGGING_RESULT (\{[^\n]+\})',all_logs,re.M)
                    ready = "Application startup complete" in all_logs if mode == "app" else '"serverInfo"' in streams[0]
                    if (probe and ready) or p.poll() is not None:
                        break
                if not (probe and ready):
                    print(all_logs[-10000:])
                    raise AssertionError((mode, level, p.poll(),ready,bool(probe)))
                result=json.loads(probe[1])
                assert result["rich"] and not result["propagate"]
                assert not result["stateless"] and result["identified"]
                assert result["disconnect"] == [True,"WARNING","Session crashed: client disconnected before response delivery",False]
                assert result["error"] == [True,"ERROR","Session crashed",True]
                assert result["levels"][0] == (20 if level=="default" else 10), result
                # Capture both stream and emitted message for each banner line, excluding its timestamp.
                needle = r"(Starting Home Assistant MCP Server\.\.\.|MCP Server URL: [^\n]+|Secret Path: [^\n]+|IMPORTANT: Copy this exact URL[^\n]+|This path is auto-generated[^\n]+|ha-mcp \d+\.\d+\.\d+(?:\.dev\d+)?|Debug logging active \(log_level applied from settings\))"
                result["banner"] = [[name,m.group().strip()] for name,stream in zip(("stdout","stderr"),streams)
                                    for m in re.finditer(needle,stream)]
                if mode == "app":
                    assert any("MCP Server URL: http://<home-assistant-ip>:9583/"+marker in line for _,line in result["banner"])
                    assert any("Starting Home Assistant" in line for _,line in result["banner"])
                    assert ("Debug logging active (log_level applied from settings)" in all_logs) == (level=="DEBUG")
                else:
                    result["transport"]="stdio"
                assert any(re.match(r"ha-mcp \d",line) for _,line in result["banner"]),result
                print(mode,level,json.dumps(result,ensure_ascii=True),flush=True)
                matrix[level] = result
            finally:
                if mode != "standalone":
                    subprocess.run(["docker","stop","-t","2","logging-"+level.lower()],stdout=subprocess.DEVNULL,check=False)
                if p.poll() is None:
                    p.terminate()
                p.wait(timeout=15)
Path("comparison.json").write_text(json.dumps(matrix,indent=2))
