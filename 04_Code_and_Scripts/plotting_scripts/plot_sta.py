import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path("output/sta")
REF_DIR = BASE / "reference/single_corner"
CUSTOM_DIR = BASE / "custom/single_corner"
OUT_DIR = BASE / "graphs"

corners = [
    "tt_025C_1v80",
    "ff_100C_1v65",
    "ff_100C_1v95",
    "ff_n40C_1v56",
    "ff_n40C_1v65",
    "ff_n40C_1v76",
    "ss_100C_1v40",
    "ss_100C_1v60",
    "ss_n40C_1v28",
    "ss_n40C_1v35",
    "ss_n40C_1v40",
    "ss_n40C_1v44",
    "ss_n40C_1v76",
]

def read_report(directory, corner):
    path = directory / f"{corner}_full.rpt"

    if not path.exists():
        raise FileNotFoundError(f"Missing report: {path}")

    text = path.read_text()

    slack_values = re.findall(
        r"([-+]?\d+(?:\.\d+)?)\s+slack\s+\(",
        text
    )

    wns_match = re.search(
        r"^\s*wns\s+([-+]?\d+(?:\.\d+)?)",
        text, re.MULTILINE | re.IGNORECASE
    )

    tns_match = re.search(
        r"^\s*tns\s+([-+]?\d+(?:\.\d+)?)",
        text, re.MULTILINE | re.IGNORECASE
    )

    if len(slack_values) < 2 or not wns_match or not tns_match:
        raise ValueError(f"Could not extract all timing values from {path}")

    return {
        "setup": float(slack_values[0]),
        "hold": float(slack_values[1]),
        "wns": float(wns_match.group(1)),
        "tns": float(tns_match.group(1)),
    }


reference = {
    corner: read_report(REF_DIR, corner)
    for corner in corners
}

custom = {
    corner: read_report(CUSTOM_DIR, corner)
    for corner in corners
}

plots = [
    ("setup", "Worst Setup Slack", "Worst Setup Slack (ns)", "worst_setup_slack.png"),
    ("hold", "Worst Hold Slack", "Worst Hold Slack (ns)", "worst_hold_slack.png"),
    ("wns", "Worst Negative Slack", "WNS (ns)", "wns.png"),
    ("tns", "Total Negative Slack", "TNS (ns)", "tns.png"),
]

for key, title, ylabel, filename in plots:
    fig, ax = plt.subplots(figsize=(14, 6))

    ref_values = [reference[c][key] for c in corners]
    custom_values = [custom[c][key] for c in corners]

    ax.plot(
        corners, ref_values,
        "o-", label="10 ns reference"
    )

    ax.plot(
        corners, custom_values,
        "s--", label="9.25 ns custom"
    )

    ax.axhline(0, color="gray", linewidth=0.8)

    ax.set_title(title)
    ax.set_xlabel("PVT corner")
    ax.set_ylabel(ylabel)

    ax.tick_params(axis="x", labelrotation=45)
    ax.legend()
    ax.grid(False)

    fig.tight_layout()
    output = OUT_DIR / filename
    fig.savefig(output, dpi=180, bbox_inches="tight")
    plt.close(fig)

    print(f"Generated: {output}")

print("\nAll four comparison graphs generated successfully!")
