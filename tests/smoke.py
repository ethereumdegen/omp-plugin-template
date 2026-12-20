"""Link the plugin in a disposable OMP home and run the real slash command."""

import asyncio
import json
import os
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]


async def check_command(home, env):
    process = await asyncio.create_subprocess_exec(
        "omp", "--mode", "rpc", "--no-session", "--model", "offline-smoke/offline",
        cwd=home, env=env, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
    )

    try:
        async with asyncio.timeout(15):
            prompt = {"id": "run", "type": "prompt", "message": "/template-text-stats café\u2003茶 🤖"}
            process.stdin.write((json.dumps(prompt) + "\n").encode())
            await process.stdin.drain()
            acknowledged = False
            output = None
            while not acknowledged or output is None:
                line = await process.stdout.readline()
                assert line, "OMP closed RPC before returning the command output"
                frame = json.loads(line)
                assert frame["type"] not in {"agent_start", "extension_error"}, frame
                if frame["type"] == "response" and frame.get("id") == "run":
                    assert frame.get("success"), frame
                    acknowledged = True
                if frame["type"] == "message_end":
                    message = frame["message"]
                    if message.get("customType") == "template-text-stats":
                        output = message["content"]
            assert output == "Words: 3\nLines: 1", output
    finally:
        process.stdin.close()
        await asyncio.wait_for(process.communicate(), timeout=5)

    assert process.returncode == 0, process.returncode
    print("OMP loaded the linked plugin and returned Rust text stats without a model call.")


with tempfile.TemporaryDirectory(prefix="omp-plugin-smoke-") as temp:
    home = Path(temp)
    env = os.environ | {
        "HOME": temp,
        "PI_CODING_AGENT_DIR": str(home / ".omp" / "agent"),
        "XDG_CONFIG_HOME": str(home / "config"),
        "XDG_DATA_HOME": str(home / "data"),
        "XDG_STATE_HOME": str(home / "state"),
        "XDG_CACHE_HOME": str(home / "cache"),
        "PATH": f"{ROOT / 'target' / 'debug'}{os.pathsep}{os.environ['PATH']}",
    }
    agent = Path(env["PI_CODING_AGENT_DIR"])
    agent.mkdir(parents=True)
    # RPC needs a selectable model at startup. A slash command must never contact it.
    (agent / "models.yml").write_text(
        """providers:
  offline-smoke:
    baseUrl: http://127.0.0.1:1/v1
    api: openai-completions
    auth: none
    models:
      - id: offline
""",
        encoding="utf-8",
    )
    subprocess.run(["omp", "plugin", "link", str(ROOT)], cwd=home, env=env, check=True, timeout=15)

    asyncio.run(check_command(home, env))
