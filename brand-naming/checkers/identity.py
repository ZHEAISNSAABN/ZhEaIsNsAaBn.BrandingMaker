"""Identity-tuple binding validator for agent/MCP/package names."""
FIELDS = ["display", "alias", "server_info", "registry_name", "package_id",
          "package_digest", "endpoint", "tls_identity"]


def validate(tuple_):
    missing = [f for f in FIELDS if not tuple_.get(f)]
    return {"complete": not missing, "missing": missing,
            "trust_key": "package_digest+endpoint+tls_identity",
            "alias_never_trust_key": True,
            "skipped_binding": "log-skipped-never-success" if missing else None}
