"""Fuse scene and tag predictions without coupling the two score scales.

JSONL stdin: one object per line with id, scene_scores and tag_scores.
The thresholds are trial defaults, not calibrated probabilities.
"""
import json
import sys


def _rank(scores):
    if not isinstance(scores, dict):
        raise ValueError("expected a score dictionary")
    for label, score in scores.items():
        if not isinstance(label, str) or not label.strip():
            raise ValueError("expected a nonempty string label")
        if type(score) not in (int, float) or not 0 <= score <= 1:
            raise ValueError("scores must be finite numbers in [0,1]")
    return sorted(scores, key=lambda label: (-scores[label], label))


def combine(scene_scores, tag_scores):
    """Select a single scene and zero or more independent subject tags."""
    scenes = _rank(scene_scores)
    scene = scenes[0] if scenes and scene_scores[scenes[0]] >= 0.3 else None
    tags = [tag for tag in _rank(tag_scores) if tag_scores[tag] >= 0.6]
    return {
        "scene": scene,
        "tags": tags,
        "review": scene is None or not tags,
        "scene_scores": scene_scores.copy(),
        "tag_scores": tag_scores.copy(),
    }


def main():
    for number, line in enumerate(sys.stdin, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            result = combine(row["scene_scores"], row["tag_scores"])
            print(json.dumps({"id": row["id"], **result}, allow_nan=False))
        except (KeyError, TypeError, ValueError) as error:
            raise SystemExit(f"line {number}: {error}") from error


if __name__ == "__main__":
    main()
