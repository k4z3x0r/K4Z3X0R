"""Kiểm tra tệp công khai trong thư mục tạm. Không thực thi nội dung tải về."""
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

REPO = "k4z3x0r/kazexor-patches"
BASE = f"repos/{REPO}"


def matches(proofs, ref, digest, source):
    for proof in proofs:
        statement = proof["verificationResult"]["statement"]
        dependencies = statement["predicate"]["buildDefinition"]["resolvedDependencies"]
        if (any(s["digest"].get("sha256") == digest for s in statement["subject"])
                and any(d["uri"].endswith("@refs/heads/" + ref)
                        and d["digest"].get("gitCommit") == source for d in dependencies)):
            return True
    return False


def verify(api, ref, tag):
    if not re.fullmatch(r"v\d+\.\d+\.\d+(?:-dev\.\d+)?", tag or ""):
        raise ValueError("Không có thẻ phù hợp")
    head = api(f"{BASE}/commits/{ref}")["sha"]

    def document(path):
        data = api(f"{BASE}/contents/{path}?ref={head}")
        return json.loads(base64.b64decode(data["content"]))

    bundle = document("patches-bundle.json")
    state = document("engineering/RELEASE_STATE.json")
    entry = state["latest_dev_release" if ref == "dev" else "latest_stable_release"]
    release = api(f"{BASE}/releases/tags/{tag}")
    commit = api(f"{BASE}/commits/{tag}")
    name = f"patches-{tag[1:]}.mpp"
    assets = [a for a in release["assets"] if a["name"] == name and a["state"] == "uploaded"]
    if (len(assets) != 1 or release["draft"] or release["prerelease"] != (ref == "dev")
            or entry["tag"] != tag or entry["commit_sha"] != commit["sha"]
            or entry["asset_name"] != name or entry["published_utc"] != release["published_at"]
            or "v" + bundle["version"] != tag or bundle["download_url"] != assets[0]["browser_download_url"]):
        raise ValueError("Danh mục, thẻ và bản phát hành chưa đồng bộ")
    asset = assets[0]
    if not (0 < asset["size"] == entry["asset_size_bytes"] <= 150_000_000):
        raise ValueError("Kích thước bất thường")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / name
        subprocess.run(["gh", "release", "download", tag, "-R", REPO, "--pattern", name,
                        "--dir", tmp], timeout=100, check=True)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if (path.stat().st_size != asset["size"] or "sha256:" + digest != asset["digest"]
                or digest != entry["asset_sha256"]):
            raise ValueError("Sai SHA-256 hoặc kích thước")
        proofs = json.loads(subprocess.check_output(["gh", "attestation", "verify", str(path),
            "--repo", REPO, "--signer-workflow", REPO + "/.github/workflows/release.yml",
            "--format", "json"], timeout=60))
        if not matches(proofs, ref, digest, commit["parents"][0]["sha"]):
            raise ValueError("Chứng thực không khớp mã nguồn")
    print(f"{ref} {tag} {commit['sha']} SHA-256 {digest}", flush=True)
