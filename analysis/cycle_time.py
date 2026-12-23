"""Read the competition firmware and add up where the cycle time goes.

    python analysis/cycle_time.py [--plot]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = {
    ("motor1Pin2", "HIGH"): "Jaws close", ("motor1Pin1", "HIGH"): "Jaws open",
    ("motor2Pin1", "HIGH"): "Cap drive, clockwise", ("motor2Pin2", "HIGH"): "Cap drive, reverse",
    ("servo2", "180"): "Rack forward", ("servo2", "0"): "Rack back",
}


def steps():
    code = (ROOT / "mecha_final_code.ino").read_text(encoding="utf-8")
    code = code[code.index("hasRun = true"):code.index("while (digitalRead")]
    active, out = None, []
    for line in code.splitlines():
        line = line.split("//")[0]
        if m := re.search(r"digitalWrite\((\w+), (HIGH|LOW)\)", line):
            if m[2] == "HIGH":
                active = LABELS[m.groups()]
            elif active and not active.startswith("Rack") and out and out[-1][0] == active:
                active = None
        elif m := re.search(r"(servo2)\.write\((\d+)\)", line):
            active = LABELS.get(m.groups())
        elif m := re.search(r"delay\((\d+)\)", line):
            out.append((active or "Wait", int(m[1]) / 1000))
    return out


if __name__ == "__main__":
    seq = steps()
    total = sum(t for _, t in seq)
    print(f"cycle {total:.2f} s, at most {3600 / total:.0f} bottles per hour")
    share = {}
    for name, t in seq:
        share[name] = share.get(name, 0) + t
    for name, t in sorted(share.items(), key=lambda kv: -kv[1]):
        print(f"  {name:<22}{t:6.2f} s  {100 * t / total:4.0f} %")
    faster = total - 6
    print(f"jaws twice as fast: {faster:.2f} s, {3600 / faster:.0f} bottles per hour")

    if "--plot" in sys.argv:
        import matplotlib.pyplot as plt
        rows = ["Jaws close", "Rack forward", "Cap drive, clockwise", "Rack back",
                "Cap drive, reverse", "Jaws open"]
        color = {"J": "#257de0", "R": "#00b894", "C": "#f47230"}
        fig, ax = plt.subplots(figsize=(8.4, 3.0), dpi=170)
        t0 = 0
        for name, t in seq:
            if name in rows:
                y = len(rows) - rows.index(name)
                ax.barh(y, t, left=t0, height=.6, color=color[name[0]])
                if t > 1.2:
                    ax.text(t0 + t / 2, y, f"{t:g} s", ha="center", va="center", fontsize=9, color="white")
                else:
                    ax.text(t0 + t + .2, y, f"{t:g} s", va="center", fontsize=9)
            t0 += t
        ax.set_yticks(range(len(rows), 0, -1), rows)
        ax.set(xlim=(0, 28.5), xlabel="Time after the IR sensor sees a bottle (s)")
        ax.axvline(total, color="#8a8a8a", lw=1, ls="--")
        ax.text(total - .2, 3.4, f"{total:.2f} s", ha="right", color="#555")
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        fig.tight_layout()
        fig.savefig(ROOT / "images/cycle_timing.png")
