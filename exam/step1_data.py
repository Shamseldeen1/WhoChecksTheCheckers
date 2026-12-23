"""Step 1. Download the real shop data and the three tools."""
import hashlib
import subprocess
import urllib.request

from exam.config import DATA, RETAIL_SHA256, RETAIL_URL, TOOL_REPOS, TOOLS


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def get_retail():
    DATA.mkdir(exist_ok=True)
    path = DATA / "online_retail.csv"
    if not path.exists():
        print("downloading the shop data (45 MB) ...")
        urllib.request.urlretrieve(RETAIL_URL, path)
    # The fingerprint proves we all use exactly the same file.
    if sha256(path) != RETAIL_SHA256:
        raise SystemExit(f"{path} is not the file this exam was built on. Delete it and run again.")
    return path


def get_tools():
    TOOLS.mkdir(exist_ok=True)
    for name, (url, commit) in TOOL_REPOS.items():
        folder = TOOLS / name
        if not folder.exists():
            print(f"downloading {name} ...")
            subprocess.run(["git", "clone", "-q", url, str(folder)], check=True)
        subprocess.run(["git", "-C", str(folder), "checkout", "-q", commit], check=True)


def main():
    get_retail()
    get_tools()


if __name__ == "__main__":
    main()
