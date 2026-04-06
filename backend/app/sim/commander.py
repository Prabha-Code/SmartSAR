from __future__ import annotations

import re
from typing import Dict


def parse_command(text: str) -> Dict:
    text = text.lower().strip()
    match = re.search(r"deploy\s+(\d+)\s+(scouts|rescuers)\s+to\s+zone\s+(\d+)", text)
    if match:
        count = int(match.group(1))
        role = "scout" if match.group(2).startswith("scout") else "rescuer"
        zone_id = f"Z{match.group(3)}"
        return {
            "action": "redeploy",
            "role": role,
            "count": count,
            "zoneId": zone_id,
            "reason": "Parsed commander directive",
        }

    if "increase risk" in text:
        return {"action": "caution", "reason": "Commander asked for higher risk tolerance"}

    return {"action": "broadcast", "reason": "No structured command detected"}
