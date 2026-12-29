"""BA-041 review set. Python 3.10+ standard library.
Default: check local review media, no network.
--download: fetch only missing files of the fixed original snapshot into BA041_Full.
Reads no credentials. Does not run downloaded code or overwrite existing files.
"""
import argparse
import hashlib
from http.client import IncompleteRead
import json
from pathlib import Path
import re
import ssl
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parent
REV = "a10858e8f152ce6e5229a62198c3e04a42e578aa"
URL = "https://raw.githubusercontent.com/zixuanyin00-prog/ba041-fold-scooter/" + REV + "/"
MANIFEST_HASH = "0739baf446886265a536371f866e906627513569ad0873c7169081099b595afd"
REVIEW = (
    ".gitattributes",
    "01_project/BA041.blend",
    "01_project/README.md",
    "02_assets/README.md",
    "02_assets/source/parts.py",
    "02_assets/source/build.py",
    "02_assets/source/finish.py",
    "02_assets/source/motion.py",
    "02_assets/source/product.py",
    "02_assets/source/render.py",
    "02_assets/source/studio.py",
    "03_cache/README.md",
    "03_cache/motion.csv",
    "07_output/BA041_Fold_Release.mp4",
    "08_preview/ContactSheet.jpg",
    "08_preview/Rerender.jpg",
    "08_preview/Versions.jpg",
    "08_preview/inspection/BA041_OneTake.mp4",
    "08_preview/checks/check_scene.py",
    "08_preview/checks/scene.txt",
    "08_preview/checks/timeline.txt",
    "08_preview/BA041_Review_v1.mp4",
    "shotlist.csv",
    "RIGHTS.md",
    "third_party_bom.csv",
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(valid, message):
    if not valid:
        raise ValueError(message)


def read_index():
    raw = (ROOT / "index" / "manifest.json").read_bytes()
    require(digest(raw) == MANIFEST_HASH, "Incorrect full manifest")
    info = json.loads(raw)
    files = {}
    for item in info["files"]:
        name = item["path"]
        require(re.fullmatch(r"[A-Za-z0-9_./-]+", name) and
                all(x not in ("", ".", "..") for x in name.split("/")), "Unexpected path")
        require(name not in files and name != "manifest.json", name)
        files[name] = item["bytes"], item["sha256"]
    require(len(files) == info["payload_files"] == 494, "Unexpected file count")
    require(sum(n for n, h in files.values()) == info["payload_bytes"], "Unexpected byte count")
    return raw, files


def check(data, entry, name):
    require((len(data), digest(data)) == entry, "Size or SHA-256 differs for " + name)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def get(name, entry):
    opener = urllib.request.build_opener(
        NoRedirect(), urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    for attempt in range(4):
        try:
            with opener.open(URL + name, timeout=70) as response:
                require(response.status == 200, "Unexpected status for " + name)
                data = response.read(entry[0] + 1)
                if len(data) < entry[0]:
                    raise IncompleteRead(data, entry[0] - len(data))
                check(data, entry, name)
                return data
        except (urllib.error.URLError, TimeoutError, ConnectionError, IncompleteRead) as error:
            code = getattr(error, "code", None)
            if attempt == 3 or (code and 300 <= code < 500 and code != 408):
                raise
            print("Transfer interrupted. Retrying", name, flush=True)
            time.sleep(3 * 2**attempt)


def main():
    p = argparse.ArgumentParser(description="BA-041 / Railframe-Studio")
    p.add_argument("--download", action="store_true", help="Retrieve missing files, about 2.6 GB")
    args = p.parse_args()
    manifest, files = read_index()
    for name in REVIEW:
        check((ROOT / name).read_bytes(), files[name], name)
    print("PASS: %d review files match the original manifest. %s" % (len(REVIEW), REV))
    if not args.download:
        print("Local check only. Use --download to get the complete snapshot.")
        return

    dest = ROOT / "BA041_Full"
    require(dest.resolve() == dest and not dest.is_symlink(), "Use a normal output directory")
    dest.mkdir(exist_ok=True)
    files["manifest.json"] = len(manifest), MANIFEST_HASH
    # Make and validate directory components before parallel file checks start.
    for name in sorted(files):
        folder = dest
        for component in Path(name).parts[:-1]:
            folder = folder / component
            require(not folder.is_symlink() and folder.resolve() == folder, str(folder))
            folder.mkdir(exist_ok=True)
            require(folder.is_dir() and folder.resolve().is_relative_to(dest), str(folder))

    def collect(name):
        entry = files[name]
        out = dest / name
        require(not out.is_symlink() and out.resolve() == out and
                out.resolve().is_relative_to(dest), "Unexpected destination path for " + name)
        if out.exists():
            check(out.read_bytes(), entry, name)
            return "verified"
        if name == "manifest.json":
            data = manifest
        elif name in REVIEW:
            data = (ROOT / name).read_bytes()
        else:
            data = get(name, entry)
        check(data, entry, name)
        with out.open("xb") as f:
            f.write(data)
        check(out.read_bytes(), entry, name)
        return "copied" if name in REVIEW or name == "manifest.json" else "fetched"

    counts = {"copied": 0, "verified": 0, "fetched": 0}
    names = sorted(files)
    with ThreadPoolExecutor(max_workers=3) as pool:
        for start in range(0, len(names), 6):
            for status in pool.map(collect, names[start:start + 6]):
                counts[status] += 1
            current = sum(counts.values())
            if current % 30 == 0 or current == len(names):
                print("Checked %d / %d files" % (current, len(names)), flush=True)
    print(counts)
    print("PASS: BA041_Full contains 494 verified assets and the original manifest.")


if __name__ == "__main__":
    main()
