import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

revision = "440300901dfe9275fd84e0b7763af1f8443ae62e"
manifest = json.loads(Path(__file__).with_name("samples.json").read_text())


def fetch(item):
    key, entry = item
    target = Path(key + ".wav")
    digest = entry["sha256"]
    if target.is_file() and hashlib.sha256(target.read_bytes()).hexdigest() == digest:
        return
    for ref in (revision, "master"):
        try:
            url = (
                "https://raw.githubusercontent.com/sgossner/VSCO-2-CE/"
                + ref
                + "/"
                + quote(entry["path"])
            )
            with urlopen(url, timeout=45) as response:
                data = response.read()
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("Sample checksum mismatch")
            target.write_bytes(data)
            return
        except (OSError, ValueError) as error:
            if ref == "master":
                raise RuntimeError("Unable to obtain " + key) from error


if __name__ == "__main__":
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(fetch, manifest.items()))
