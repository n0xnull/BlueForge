"""Check: kebijakan default UFW untuk incoming = deny/reject.

PASS bila `ufw status verbose` melaporkan "Default: deny (incoming)" atau
"reject (incoming)". Fallback: baca /etc/default/ufw (DEFAULT_INPUT_POLICY).
"""
import subprocess


def run(ctx=None):
    try:
        out = subprocess.run(
            ["ufw", "status", "verbose"],
            capture_output=True, text=True, timeout=10
        )
        text = (out.stdout + out.stderr).lower()
        if "default:" in text:
            for line in text.splitlines():
                if line.strip().startswith("default:"):
                    passed = ("deny (incoming)" in line) or ("reject (incoming)" in line)
                    return {"passed": passed, "evidence": {"ufw_default_line": line.strip()}}
    except FileNotFoundError:
        pass
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}

    try:
        with open("/etc/default/ufw", "r", encoding="utf-8", errors="ignore") as f:
            conf = f.read()
        m = None
        import re
        m = re.search(r'(?i)^DEFAULT_INPUT_POLICY="?(\w+)"?', conf, re.MULTILINE)
        policy = m.group(1).lower() if m else None
        passed = policy in ("deny", "reject")
        return {"passed": passed, "evidence": {"default_input_policy": policy}}
    except Exception:
        return {"passed": False, "evidence": {"ufw": "unknown"}}
