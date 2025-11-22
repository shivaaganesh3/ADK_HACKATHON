# normalize.py
# Usage: python normalize.py ref/sbom/cyclonedx_example.json

import json
import sys
from urllib.parse import urlparse
import re

def parse_purl(purl):
    # very small purl parse for common ecosystems; not full parser
    # examples: pkg:maven/org.apache.logging.log4j/log4j-core@2.13.3
    try:
        if not purl or not purl.startswith("pkg:"):
            return {}
        body = purl[4:]
        ecosystem, rest = body.split("/", 1)
        if "@" in rest:
            path, version = rest.rsplit("@", 1)
        else:
            path, version = rest, ""
        # path may contain group/artifact or npm package
        return {"purl": purl, "ecosystem": ecosystem, "path": path, "version": version}
    except Exception:
        return {}

def normalize_cyclonedx(obj):
    comps = obj.get("components", [])
    out = []
    for c in comps:
        group = c.get("group") or None
        name = c.get("name") or c.get("artifactId") or None
        version = c.get("version") or c.get("versionInfo") or ""
        purl = c.get("purl") or c.get("bom-ref") or None

        # if name seems like "group:artifact", split it
        if name and ":" in name and not group:
            parts = name.split(":",1)
            group = parts[0]
            name = parts[1]

        canonical_name = f"{group}:{name}" if group else name

        # infer ecosystem from purl if available
        ecosystem = None
        if purl:
            parsed = parse_purl(purl)
            ecosystem = parsed.get("ecosystem")

        # fallback small heuristics
        if not ecosystem:
            if group and '.' in group:
                ecosystem = "maven"
            elif re.match(r'^[a-zA-Z0-9_\-]+$', name):
                ecosystem = "npm/pypi/unknown"

        out.append({
            "name": canonical_name,
            "artifact": name,
            "group": group,
            "version": version,
            "purl": purl,
            "language": ecosystem
        })
    return out

def normalize_spdx(obj):
    pkgs = obj.get("packages", [])
    out = []
    for p in pkgs:
        name = p.get("name")
        version = p.get("versionInfo","")
        download = p.get("downloadLocation") or p.get("externalRefs", None)
        out.append({
            "name": name,
            "artifact": name.split(":")[-1] if ":" in name else name,
            "group": None,
            "version": version,
            "purl": download,
            "language": "unknown"
        })
    return out

def normalize_minimal(obj):
    comps = obj.get("components", []) or []
    out = []
    for c in comps:
        nm = c.get("name")
        version = c.get("version","")
        group = None
        artifact = nm
        if nm and ":" in nm:
            group, artifact = nm.split(":",1)
            canonical = f"{group}:{artifact}"
        else:
            canonical = nm
        out.append({
            "name": canonical,
            "artifact": artifact,
            "group": group,
            "version": version,
            "purl": c.get("purl"),
            "language": "unknown"
        })
    return out

def normalize_sbom(content):
    """
    Accepts bytes or string containing JSON (CycloneDX/Minimal/SPDX)
    Returns: dict { "components": [...], "errors": [] }
    """
    errors = []
    try:
        if isinstance(content, bytes):
            content = content.decode("utf-8")
        obj = json.loads(content)
    except Exception as e:
        return {"components": [], "errors": [f"json_parse_error: {str(e)}"]}

    # detect type
    if obj.get("bomFormat","").lower() == "cyclonedx" or obj.get("components") is not None:
        # prefer cyclonedx path
        try:
            comps = normalize_cyclonedx(obj)
            return {"components": comps, "errors": []}
        except Exception as e:
            errors.append(f"cyclonedx_normalize_error: {str(e)}")

    if obj.get("spdxVersion") or obj.get("packages"):
        try:
            comps = normalize_spdx(obj)
            return {"components": comps, "errors": []}
        except Exception as e:
            errors.append(f"spdx_normalize_error: {str(e)}")

    # last attempt: try minimal format
    try:
        comps = normalize_minimal(obj)
        return {"components": comps, "errors": []}
    except Exception as e:
        errors.append(f"minimal_normalize_error: {str(e)}")

    return {"components": [], "errors": errors}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python normalize.py <sbom.json>")
        sys.exit(1)
    path = sys.argv[1]
    with open(path,"rb") as f:
        content = f.read()
    result = normalize_sbom(content)
    print(json.dumps(result, indent=2))
