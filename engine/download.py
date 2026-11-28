"""Verified parallel ranges for large runtime artifacts; never a full-response fallback."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path
import re
import time
from urllib.request import Request, urlopen


def fetch(url: str, output: Path, workers: int, block: int, expected_sha256: str | None) -> None:
    for attempt in range(5):
        try:
            with urlopen(Request(url, headers={"Range": "bytes=0-0"}), timeout=20) as response:
                match = re.fullmatch(r"bytes 0-0/(\d+)", response.headers.get("Content-Range", ""))
                if response.status != 206 or not match:
                    raise RuntimeError("server did not honor bounded range probe")
                size = int(match[1])
                if len(response.read(2)) != 1:
                    raise RuntimeError("incorrect range probe length")
            break
        except OSError as exc:
            print(f"probe retry {attempt + 1}: {exc}", flush=True)
            if attempt == 4:
                raise
            time.sleep(attempt + 1)
    output.parent.mkdir(parents=True, exist_ok=True)
    parts = Path(".tmp/weights_fetch") / output.name
    parts.mkdir(parents=True, exist_ok=True)

    def download(index: int) -> int:
        start, end = index * block, min(size, (index + 1) * block) - 1
        target = parts / f"{index:05}.part"
        if target.exists() and target.stat().st_size == end - start + 1:
            return target.stat().st_size
        for attempt in range(5):
            try:
                offset = target.stat().st_size if target.exists() else 0
                resumed_start = start + offset
                with urlopen(Request(url, headers={"Range": f"bytes={resumed_start}-{end}"}), timeout=20) as response:
                    if response.status != 206 or response.headers.get("Content-Range") != f"bytes {resumed_start}-{end}/{size}":
                        raise RuntimeError("server ignored or changed requested range")
                    request_started = time.monotonic()
                    with target.open("ab") as stream:
                        remaining = end - resumed_start + 1
                        while remaining:
                            if time.monotonic() - request_started > 120:
                                raise TimeoutError("range exceeded 120 seconds; partial bytes preserved")
                            chunk = response.read1(min(256 * 1024, remaining))
                            if not chunk:
                                raise OSError("truncated range")
                            stream.write(chunk)
                            remaining -= len(chunk)
                return target.stat().st_size
            except OSError as exc:
                print(f"part {index} retry {attempt + 1}: {exc}", flush=True)
                if attempt == 4:
                    raise
                time.sleep(min(attempt + 1, 4))
        raise AssertionError("unreachable")

    count = (size + block - 1) // block
    received = 0
    failures = []
    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as executor:
        for future in as_completed([executor.submit(download, i) for i in range(count)]):
            try:
                received += future.result()
            except Exception as exc:
                failures.append(str(exc))
                print(f"range failed after retries: {exc}", flush=True)
                continue
            print(f"{received}/{size} completed bytes (including cache); elapsed {time.perf_counter() - started:.1f}s", flush=True)
    if failures:
        raise RuntimeError(f"{len(failures)} ranges failed; completed parts preserved for retry: {failures}")
    temporary = output.with_suffix(output.suffix + ".part")
    digest = hashlib.sha256()
    with temporary.open("wb") as stream:
        for i in range(count):
            with (parts / f"{i:05}.part").open("rb") as part:
                while chunk := part.read(1024 * 1024):
                    stream.write(chunk)
                    digest.update(chunk)
    sha256 = digest.hexdigest()
    if expected_sha256 and sha256 != expected_sha256:
        raise RuntimeError(f"SHA256 mismatch: {sha256}")
    temporary.replace(output)
    result = {"url": url, "bytes": size, "sha256": sha256, "elapsed_seconds": time.perf_counter() - started}
    output.with_suffix(output.suffix + ".source.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=32)
    parser.add_argument("--block-mb", type=int, default=8)
    parser.add_argument("--sha256")
    args = parser.parse_args()
    fetch(args.url, args.output, args.workers, args.block_mb * 1024 * 1024, args.sha256)
