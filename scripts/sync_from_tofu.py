import subprocess
import shutil
from pathlib import Path
import os

def tofu_output(name):
    result = subprocess.run(
        ["tofu", "output", "-raw", name],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()
 
ip_bastion = tofu_output("bastion_public")
ip_app = tofu_output("internal_app")
ip_db = tofu_output("internal_db")

print(ip_bastion)
print(ip_app)
print(ip_db)


def write_hosts(HOSTS_PATH, ip_app, ip_db):
        text = f"""[app]
app01 ansible_host={ip_app}

[database]
db01 ansible_host={ip_db}

[servers:children]
app
database

[all:vars]
ansible_user=ubuntu
ansible_python_interpreter=auto_silent
"""

        Path(HOSTS_PATH).write_text(text, encoding="utf-8")
        print("wrote", HOSTS_PATH)


def update_ssh_config(config_path, ip_bastion):
    path = Path(config_path)
    if not path.is_file():
        raise FileNotFoundError(f"ssh config not found: {path}")

    bak = path.with_name(path.name + ".bak")
    shutil.copy2(path, bak)
    print("backup", bak)

    text = path.read_text(encoding="utf-8")

    start = text.find("Host yc-bastion")
    if start < 0:
        raise SystemExit("Host yc-bastion not found in ssh config")

    print("found yc-bastion at", start)

    search_from = start + len("Host yc-bastion")
    end = text.find("\nHost ", search_from)
    if end < 0:
        end = len(text)
    before = text[:start]
    block = text[start:end]
    after = text[end:]
    lines = block.splitlines(keepends=True)
    new_lines = []
    replaced = False
    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith("HostName"):
            indent = line[: len(line) - len(stripped)]
            ending = ""
            if line.endswith("\r\n"):
                ending = "\r\n"
            elif line.endswith("\n"):
                ending = "\n"
            new_lines.append(f"{indent}HostName {ip_bastion}{ending}")
            replaced = True
        else:
            new_lines.append(line)
    if not replaced:
        raise SystemExit("HostName not found under Host yc-bastion")
    new_text = before + "".join(new_lines) + after
    path.write_text(new_text, encoding="utf-8")
    print("updated HostName ->", ip_bastion)


HOSTS_PATH = r"C:\Users\user\Documents\devops\diary-lab\ansible\inventory\hosts"
write_hosts(HOSTS_PATH, ip_app, ip_db)

update_ssh_config(r"C:\Users\user\.ssh\config", ip_bastion)