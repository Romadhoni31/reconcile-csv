from __future__ import annotations

from typing import Any


def render_markdown(res: dict[str, Any]) -> str:
    c = res["counts"]
    lines = [
        "# Reconcile CSV Report",
        f"- Left: `{res['left']}` ({c['left_rows']} keys, {c['left_dup_keys']} dups)",
        f"- Right: `{res['right']}` ({c['right_rows']} keys, {c['right_dup_keys']} dups)",
        f"- Keys: `{', '.join(res['keys'])}`",
        f"- Status: **{res['status']}** (exit={res['exit_code']})",
        f"- Only left: {c['only_left']} | Only right: {c['only_right']} | Mismatches: {c['mismatches']}",
    ]
    for m in res["samples"]["mismatches"][:10]:
        lines.append(f"- Mismatch `{m['key']}` col `{m['column']}`: {m['left']} vs {m['right']}")
    return "\n".join(lines) + "\n"
