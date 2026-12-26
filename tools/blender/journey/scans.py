"""Download or check the Poly Haven scans the scenes use (all CC0).

    python3 scans.py get     download what is missing into .work/scans
    python3 scans.py check   report anything missing or damaged, download nothing but the file lists

scans.txt lists one scan a line as id:resolution.
"""
import hashlib, json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("JOURNEY_WORK") or os.path.join(HERE, ".work")
SCANS, LISTS = os.path.join(WORK, "scans"), os.path.join(WORK, "files")
MAPS = {"Diffuse": "diff", "nor_gl": "nor", "Rough": "rough", "Displacement": "disp", "AO": "ao"}


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "scene-builder/1.0"})
    return urllib.request.urlopen(request, timeout=300).read()


def files(spec):
    """(url, path, size, md5) for every file of one scan."""
    name, _, size = spec.partition(":")
    path = os.path.join(LISTS, f"{name}.json")
    if not os.path.exists(path):
        os.makedirs(LISTS, exist_ok=True)
        with open(path, "wb") as f:
            f.write(fetch(f"https://api.polyhaven.com/files/{name}"))
    with open(path) as f:
        info = json.load(f)
    if "hdri" in info:
        kinds = info["hdri"][size]
        entry = kinds.get("hdr") or kinds["exr"]
        return [(entry["url"], f"hdri/{name}_{size}.{entry['url'].rsplit('.', 1)[1]}", entry["size"], entry.get("md5"))]
    if "fbx" not in info:  # a plain texture; models list their maps too
        found = []
        for key, short in MAPS.items():
            if size in info.get(key, {}):
                kind = "jpg" if "jpg" in info[key][size] else "png"
                entry = info[key][size][kind]
                found.append((entry["url"], f"tex/{name}/{short}.{kind}", entry["size"], entry.get("md5")))
        return found
    entry = info["blend"][size]["blend"]
    parts = [(v["url"], f"{name}/{k}", v["size"], v.get("md5")) for k, v in entry.get("include", {}).items()]
    return [(entry["url"], f"{name}/{name}.blend", entry["size"], entry.get("md5")), *parts]


def good(path, size, md5):
    if not os.path.exists(path) or os.path.getsize(path) != size:
        return False
    if not md5:
        return True
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "md5").hexdigest() == md5


def handle(job, download):
    url, name, size, md5 = job
    path = os.path.join(SCANS, name)
    if good(path, size, md5):
        return None
    if not download:
        return name
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(fetch(url))
    return None if good(path, size, md5) else name


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "check"
    if mode not in ("get", "check"):
        sys.exit(__doc__)
    with open(os.path.join(HERE, "scans.txt")) as f:
        specs = f.read().split()
    with ThreadPoolExecutor(10) as pool:
        jobs = [job for group in pool.map(files, specs) for job in group]
        bad = [name for name in pool.map(lambda job: handle(job, mode == "get"), jobs) if name]
    print(f"{len(specs)} scans, {len(jobs)} files, {sum(j[2] for j in jobs) / 1e9:.1f} GB, {len(bad)} missing or damaged")
    for name in bad:
        print("  ", name)
    sys.exit(bool(bad))
