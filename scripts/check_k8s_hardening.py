import sys
from pathlib import Path

import yaml


def fail(msg: str) -> None:
    print(f"ERROR: {msg}")
    sys.exit(1)


def main() -> None:
    if len(sys.argv) != 2:
        fail("Usage: python check_k8s_hardening.py <manifest-file>")

    manifest_path = Path(sys.argv[1])
    if not manifest_path.exists():
        fail(f"Manifest file not found: {manifest_path}")

    docs = list(yaml.safe_load_all(manifest_path.read_text()))
    deployment = None

    for doc in docs:
        if doc and doc.get("kind") == "Deployment":
            deployment = doc
            break

    if not deployment:
        fail("No Deployment found in manifest")

    containers = deployment["spec"]["template"]["spec"]["containers"]
    if not containers:
        fail("No containers found in Deployment")

    c = containers[0]

    if "readinessProbe" not in c:
        fail("readinessProbe is missing")

    if "livenessProbe" not in c:
        fail("livenessProbe is missing")

    resources = c.get("resources", {})
    requests = resources.get("requests", {})
    limits = resources.get("limits", {})

    if "cpu" not in requests or "memory" not in requests:
        fail("cpu/memory requests are missing")

    if "cpu" not in limits or "memory" not in limits:
        fail("cpu/memory limits are missing")

    print("Kubernetes hardening checks passed.")


if __name__ == "__main__":
    main()
