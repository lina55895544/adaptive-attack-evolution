"""Q-table experiment provenance helpers used to prevent cross-condition reuse."""

import hashlib
import json
from pathlib import Path

from src.network_model import TOPOLOGY_V3_FAMILY, TOPOLOGY_V3_R2, topology_fingerprint


def _digest(path):
    hasher = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def write_q_metadata(q_table_path, *, topology_id, sensor_c_enabled=False,
                     sensor_c_detect_prob=None, sensor_c_block_prob=None,
                     feedback_mode="full", experiment_version=None):
    q_path = Path(q_table_path)
    metadata = {
        "metadata_schema_version": 1,
        "experiment_version": experiment_version or topology_id,
        "topology_id": topology_id,
        "topology_fingerprint": topology_fingerprint(topology_id),
        "sensor_c": {
            "enabled": bool(sensor_c_enabled),
            "detect_prob": sensor_c_detect_prob if sensor_c_enabled else None,
            "block_prob": sensor_c_block_prob if sensor_c_enabled else None,
        },
        "feedback_mode": feedback_mode,
        "state_schema_version": 2,
        "q_state_defense_mode": "collapsed" if topology_id in TOPOLOGY_V3_FAMILY else "observed",
        "q_table_sha256": _digest(q_path),
    }
    metadata_path = q_path.with_name(q_path.name + ".metadata.json")
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata_path


def validate_q_metadata(q_table_path, *, topology_id, sensor_c_enabled=False,
                        sensor_c_detect_prob=None, sensor_c_block_prob=None,
                        feedback_mode="full", require_metadata=False):
    """Raise ValueError if a table's recorded experiment condition differs."""
    q_path = Path(q_table_path)
    metadata_path = q_path.with_name(q_path.name + ".metadata.json")
    if not metadata_path.is_file():
        if require_metadata or topology_id in TOPOLOGY_V3_FAMILY:
            raise ValueError(f"Q-table provenance missing: {metadata_path}")
        return None  # historical v1/v2 table compatibility
    try:
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(f"Invalid Q-table provenance: {error}") from error
    expected = {
        "topology_id": topology_id,
        "feedback_mode": feedback_mode,
        "sensor_c": {
            "enabled": bool(sensor_c_enabled),
            "detect_prob": sensor_c_detect_prob if sensor_c_enabled else None,
            "block_prob": sensor_c_block_prob if sensor_c_enabled else None,
        },
    }
    if topology_id == TOPOLOGY_V3_R2:
        expected["topology_fingerprint"] = topology_fingerprint(topology_id)
    for field, value in expected.items():
        if metadata.get(field) != value:
            raise ValueError(
                f"Q-table condition mismatch for {field}: "
                f"table={metadata.get(field)!r}, requested={value!r}"
            )
    if metadata.get("q_table_sha256") != _digest(q_path):
        raise ValueError("Q-table has changed since its provenance metadata was written")
    return metadata
