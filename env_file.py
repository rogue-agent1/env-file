#!/usr/bin/env python3
""".env file parser and writer."""
import re

def parse(content: str) -> dict:
    env = {}
    for line in content.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r'(?:export\s+)?(\w+)\s*=\s*(.*)', line)
        if m:
            key = m.group(1)
            val = m.group(2).strip()
            if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
                val = val[1:-1]
            # Inline comments (unquoted)
            elif "#" in val:
                val = val.split("#")[0].strip()
            env[key] = val
    return env

def load(path: str) -> dict:
    with open(path) as f:
        return parse(f.read())

def write(env: dict, path: str):
    with open(path, "w") as f:
        for k, v in sorted(env.items()):
            if " " in v or "#" in v:
                f.write(f'{k}="{v}"\n')
            else:
                f.write(f"{k}={v}\n")

def apply(env: dict):
    import os
    for k, v in env.items():
        os.environ[k] = v

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        env = load(sys.argv[1])
        for k, v in env.items():
            print(f"{k}={v}")

def test():
    content = ("# Comment\n"
        "DB_HOST=localhost\n"
        "DB_PORT=5432\n"
        'DB_NAME="my database"\n'
        "API_KEY='secret123'\n"
        "export PATH=/usr/bin\n"
        "VALUE=hello # inline comment\n"
        "EMPTY=\n")
    env = parse(content)
    assert env["DB_HOST"] == "localhost"
    assert env["DB_PORT"] == "5432"
    assert env["DB_NAME"] == "my database"
    assert env["API_KEY"] == "secret123"
    assert env["PATH"] == "/usr/bin"
    assert env["VALUE"] == "hello"
    assert env["EMPTY"] == ""
    # Write and reload
    import tempfile, os
    path = tempfile.mktemp()
    write(env, path)
    env2 = load(path)
    assert env2["DB_HOST"] == "localhost"
    assert env2["DB_NAME"] == "my database"
    os.unlink(path)
    print("  env_file: ALL TESTS PASSED")
