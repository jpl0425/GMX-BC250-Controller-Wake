"""Electrical check: every net, what is on it, and rules that must hold (no supply shorted to GND etc.)."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
nets = {}
for f in b.GetFootprints():
    for p in f.Pads():
        n = p.GetNetname() or "(no net)"
        nets.setdefault(n, []).append(f"{f.GetReference()}.{p.GetNumber()}")
def pico(pin): return f"J1.{pin}" if pin <= 20 else f"J2.{pin-20}"
lines = ["NETS:"] + [f"  {n:12s} {' '.join(sorted(v))}" for n, v in sorted(nets.items())]
ok = []; bad = []
def chk(name, cond): (ok if cond else bad).append(name)
G = set(nets["GND"])
for pin in (3, 8, 13, 18, 23, 28, 33, 38): chk(f"Pico pin {pin} (GND per pinout) on GND", pico(pin) in G)
chk("Pico pin 39 VSYS only on VSYS net with D1 cathode", sorted(nets["VSYS"]) == sorted([pico(39), "D1.1"]))
chk("Pico pin 40 VBUS not connected", pico(40) in nets.get("(no net)", []))
for pin in (30, 35, 36, 37): chk(f"Pico pin {pin} (RUN/ADC_VREF/3V3/3V3_EN) not connected", pico(pin) in nets.get("(no net)", []))
chk("+5VSB only J8 pad and D1 anode", sorted(nets["+5VSB"]) == ["D1.2", "J8.1"])
chk("GP2 (pin 4) -> Q1 gate + R1 only", sorted(nets["GP2_PWRBTN"]) == sorted([pico(4), "Q1.1", "R1.1"]))
chk("GP3 (pin 5) -> Q2 gate + R2 only", sorted(nets["GP3_PSON"]) == sorted([pico(5), "Q2.1", "R2.1"]))
chk("GP4 (pin 6) -> R3 only", sorted(nets["GP4_SENSE"]) == sorted([pico(6), "R3.1"]))
chk("GP5 (pin 7) -> SW1 pad 4 only", sorted(nets["GP5_SW"]) == sorted([pico(7), "SW1.4"]))
chk("PWR_BTN = Q1 drain + J6", sorted(nets["PWR_BTN"]) == ["J6.1", "Q1.3"])
chk("PS_ON = Q2 drain + J5", sorted(nets["PS_ON"]) == ["J5.1", "Q2.3"])
chk("PC_ON = R3 + J4", sorted(nets["PC_ON"]) == ["J4.1", "R3.2"])
chk("Q1/Q2 sources, R1/R2 low ends, SW1 pad 1, J3, J7 on GND", all(x in G for x in ["Q1.2", "Q2.2", "R1.2", "R2.2", "SW1.1", "J3.1", "J7.1"]))
chk("No supply net (+5VSB, VSYS) shares any pad with GND", not (set(nets["+5VSB"]) | set(nets["VSYS"])) & G)
lines += ["", "CHECKS:"] + [f"  PASS  {c}" for c in ok] + [f"  FAIL  {c}" for c in bad]
lines.append(f"\n{len(ok)} passed, {len(bad)} failed")
print("\n".join(lines)); open(sys.argv[2], "w").write("\n".join(lines) + "\n")
