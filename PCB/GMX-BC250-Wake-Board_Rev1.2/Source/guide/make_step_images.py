"""All step pictures for the Wake Board PCB build guide (readable callouts)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from annotate import annotate, YEL, CYAN, ORG, RED, GRN, PUR, WHITE

R = "/home/claude/pcb/renders/GMX-BC250-Wake-Board_Rev1.2_"
C = "/tmp/clean2/"
OUT = "/home/claude/pcb/guide/img"; os.makedirs(OUT, exist_ok=True)
FULL = (0, 0, 2963, 1830)
def bp(x, y): return ((x + 6.0449) * 40 + 70, (y + 0.0392) * 40 + 70)   # board mm -> render px

for opt in ("A", "B"):
    A = opt == "A"
    parts = R + ("top_parts_OptionA.png" if A else "top_parts.png")
    pico = R + ("top_with_Pico_OptionA.png" if A else "top_with_Pico.png")
    # ---- parts overview
    if A:
        po = [dict(at=bp(24.4, 13.8), text=["Q2: leave EMPTY"], side="top", pos=0.30, color=RED, r=40),
              dict(at=bp(21.7, 14.0), text=["R2: leave EMPTY"], side="bottom", pos=0.30, color=RED, r=34),
              dict(at=bp(24.4, 4.8), text=["J5: no wire"], side="top", pos=0.62, color=RED, r=36)]
        sub = "Option A: Q2, R2 and J5 stay empty"
    else:
        po = [dict(at=bp(24.4, 13.8), text=["Q2 fitted"], side="top", pos=0.30, color=GRN, r=40),
              dict(at=bp(21.7, 14.0), text=["R2 fitted"], side="bottom", pos=0.30, color=GRN, r=34),
              dict(at=bp(24.4, 4.8), text=["J5 used (green wire)"], side="top", pos=0.66, color=GRN, r=36)]
        sub = "Option B: every part is fitted"
    annotate(parts, f"{OUT}/{opt}01_Board.png", (0, 0, 2963, 1000), "Option " + opt + ": the finished board", po, sub=sub)
    # ---- SMD parts (zoom on the top area)
    x0, y0 = bp(-1, 1); x1, y1 = bp(60, 21.5)
    co = [dict(at=bp(8.5, 14), text=["SW1"], side="bottom", pos=0.09, r=44),
          dict(at=bp(16.2, 13), text=["R3  1k"], side="bottom", pos=0.25),
          dict(at=bp(32.6, 13.5), text=["Q1", "dot = pin 1"], side="bottom", pos=0.62 if A else 0.66),
          dict(at=bp(29.9, 14), text=["R1  10k"], side="top", pos=0.50),
          dict(at=bp(54.0, 4.8), text=["D1", "band to the RIGHT"], side="top", pos=0.86, color=ORG)]
    if not A:
        co += [dict(at=bp(24.4, 13.5), text=["Q2", "dot = pin 1"], side="bottom", pos=0.44),
               dict(at=bp(21.7, 14), text=["R2  10k"], side="top", pos=0.26)]
    annotate(parts, f"{OUT}/{opt}03_SMD.png", (x0, y0, x1, y1), "Small parts: solder these first",
             co, sub="Match each part to its label printed on the board")
    # ---- sockets
    annotate(parts, f"{OUT}/{opt}04_Sockets.png", FULL, "J1 and J2: the Pico sockets",
             [dict(at=bp(30.5, 22), text=["J1  (20-pin socket)"], side="top", pos=0.5, ring=False),
              dict(at=bp(30.5, 39.78), text=["J2  (20-pin socket)"], side="bottom", pos=0.5, ring=False)],
             sub="Sockets on the TOP side, soldered from the BOTTOM side")
    # ---- Pico plugged in
    annotate(pico, f"{OUT}/{opt}07_Pico.png", FULL, "Plug the Pico into J1 and J2",
             [dict(at=bp(57.0, 30.9), text=["USB end", "at the right edge"], side="top", pos=0.82, color=CYAN),
              dict(at=bp(44.0, 27.4), text=["Parts side UP", "(BOOTSEL button on top)"], side="bottom", pos=0.55)],
             sub="All 40 Pico pins go into the sockets")
    # ---- wire pads
    pads = [dict(at=bp(49.0, 4.8), text=["J8  +5VSB", "PURPLE"], side="top", pos=0.88, color=PUR, r=36),
            dict(at=bp(40.8, 4.8), text=["J7  GND", "BLACK (PSU)"], side="top", pos=0.64, r=36),
            dict(at=bp(32.6, 4.8), text=["J6  PWR BTN", "ORANGE"], side="bottom", pos=0.62, color=ORG, r=36),
            dict(at=bp(16.2, 4.8), text=["J4  PC ON", "YELLOW"], side="bottom", pos=0.28, color=YEL, r=36),
            dict(at=bp(8.0, 4.8), text=["J3  GND", "BLACK (BC-250)"], side="top", pos=0.14, r=36)]
    if not A:
        pads.append(dict(at=bp(24.4, 4.8), text=["J5  PS_ON", "GREEN"], side="top", pos=0.40, color=GRN, r=36))
    annotate(pico, f"{OUT}/{opt}_pads.png", (0, 0, 2963, 1000),
             "Wire pads: Option " + opt, pads,
             sub=("J5 PS_ON stays EMPTY in Option A" if A else "All 6 pads are used in Option B"))

# ---------- BC-250 / PSU / Pico pictures (clean renders, big callouts) ----------
annotate(C + "S_04_Flash_Firmware.png", f"{OUT}/flash.png", (200, 90, 1660, 760), "Flash the firmware",
         [dict(at=(306, 335), text=["1. HOLD BOOTSEL"], side="top", pos=0.18),
          dict(at=(420, 180), text=["2. PLUG IN USB", "then let go"], side="top", pos=0.55, ring=False),
          dict(at=(975, 335), text=["3. Drag the .uf2", "onto this drive"], side="bottom", pos=0.58)],
         sub="Pico W: ..._PicoW.uf2   |   Pico 2 W: ..._Pico2W.uf2")
annotate(C + "S_05_Teach_Controller.png", f"{OUT}/teach.png", (80, 100, 1010, 830), "Teach the controller",
         [dict(at=(306, 337), text=["HOLD BOOTSEL", "5-10 s, let go"], side="top", pos=0.25),
          dict(at=(353, 358), text=["LED"], side="top", pos=0.58, color=GRN),
          dict(at=(780, 465), text=["Controller ON", "(centre button)"], side="bottom", pos=0.75, color=CYAN),
          dict(at=(520, 520), text=["A few cm apart"], side="bottom", pos=0.30, color=WHITE, ring=False)],
         sub="Fast blink = learn mode", width=1000)
annotate(C + "R4_BC250_Top_AUTO_PWRON1.png", f"{OUT}/autopwron.png", (200, 380, 1120, 680), "BC-250 top: AUTO_PWRON1",
         [dict(at=(445, 520), text=["JUMPER ON PINS 2-3", "away from the triangle"], side="top", pos=0.30, r=60),
          dict(at=(258, 520), text=["Triangle = pin 1"], side="bottom", pos=0.12, color=CYAN),
          dict(at=(918, 520), text=["CLRCMOS1:", "leave alone"], side="bottom", pos=0.80, color=WHITE, ring=False)])
annotate(C + "R2_BC250_Bottom_PowerButton_MeterCheck.png", f"{OUT}/meter_pwr.png", (0, 380, 1450, 880),
         "BC-250 bottom: find the power-button pad",
         [dict(at=(930, 610), text=["RED probe", "0 V only while button held"], side="top", pos=0.70, color=RED),
          dict(at=(470, 815), text=["BLACK probe", "ground pad"], side="bottom", pos=0.30),
          dict(at=(1030, 690), text=["copper 'X' pad"], side="bottom", pos=0.75, color=WHITE, ring=False)],
         sub="Meter on DC volts")
annotate(C + "R1_BC250_Bottom_PowerButton_Ground.png", f"{OUT}/solder_pwr.png", (0, 30, 1450, 1060),
         "BC-250 bottom: solder 2 wires",
         [dict(at=(930, 610), text=["ORANGE wire", "to J6 PWR BTN"], side="top", pos=0.72, color=ORG),
          dict(at=(470, 815), text=["BLACK wire", "to J3 GND"], side="bottom", pos=0.25)])
annotate(C + "R3_BC250_Top_TPMS1_Pin9.png", f"{OUT}/meter_tpms.png", (440, 560, 1240, 900), "BC-250 top: TPMS1 pin 9",
         [dict(at=(840, 720), text=["PIN 9  (RED probe)", "PC on = 3.3 V, off = 0 V"], side="top", pos=0.38, color=YEL),
          dict(at=(980, 720), text=["Missing pin", "(landmark)"], side="bottom", pos=0.78, color=ORG),
          dict(at=(568, 810), text=["TPMS1 label"], side="bottom", pos=0.15, color=WHITE, ring=False)],
         sub="Black probe on any ground")
annotate(C + "S_10_TPMS1_Connect.png", f"{OUT}/connect_tpms.png", (440, 560, 1240, 900), "Connect TPMS1 pin 9",
         [dict(at=(840, 720), text=["Dupont lead on PIN 9", "other end to J4 PC ON"], side="top", pos=0.40, color=YEL),
          dict(at=(980, 720), text=["Missing pin", "(landmark)"], side="bottom", pos=0.78, color=ORG)])
annotate(C + "S_A07_ATX_Extension.png", f"{OUT}/A_atx.png", (60, 120, 1420, 980), "Option A: ATX extension cable",
         [dict(at=(1268, 600), text=["Far end:", "plugs into nothing"], side="top", pos=0.90, color=WHITE, ring=False),
          dict(at=(320, 520), text=["Extension socket"], side="top", pos=0.32, color=WHITE, ring=False),
          dict(at=(901, 439), text=["PURPLE (+5VSB)", "tap: wire to J8"], side="top", pos=0.62, color=PUR),
          dict(at=(850, 655), text=["BLACK (GND)", "tap: wire to J7"], side="bottom", pos=0.30),
          dict(at=(1000, 708), text=["GREEN joined to BLACK", "PSU always on"], side="bottom", pos=0.80, color=GRN, r=45),
          dict(at=(160, 520), text=["PSU plug"], side="top", pos=0.10, color=WHITE, ring=False)])
annotate(C + "S_B07_ATX_Extension.png", f"{OUT}/B_atx.png", (60, 120, 1420, 980), "Option B: ATX extension cable",
         [dict(at=(1268, 600), text=["Far end:", "plugs into nothing"], side="top", pos=0.90, color=WHITE, ring=False),
          dict(at=(320, 520), text=["Extension socket"], side="top", pos=0.32, color=WHITE, ring=False),
          dict(at=(901, 439), text=["PURPLE (+5VSB)", "tap: wire to J8"], side="top", pos=0.62, color=PUR),
          dict(at=(850, 655), text=["BLACK (GND)", "tap: wire to J7"], side="bottom", pos=0.22),
          dict(at=(901, 689), text=["GREEN (PS_ON)", "tap: wire to J5"], side="bottom", pos=0.70, color=GRN),
          dict(at=(160, 520), text=["PSU plug"], side="top", pos=0.10, color=WHITE, ring=False)],
         sub="Green is NOT joined to black in Option B")
# ---- Bazzite terminal, drawn large
from PIL import Image, ImageDraw, ImageFont
M = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 34)
Hf = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
im = Image.new("RGB", (1500, 760), (30, 30, 34)); d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1500, 90], fill=(22, 32, 28)); d.text((24, 45), "Konsole (terminal) on Bazzite", font=Hf, fill="white", anchor="lm")
y = 140
for line, col in [("Command 1 - type it as ONE line (space before /etc):", (120, 220, 255)),
                  ("sudo ln -sf /usr/lib/systemd/system/poweroff.target", (255, 255, 255)),
                  ("    /etc/systemd/system/suspend.target", (255, 255, 255)),
                  ("Type your password (nothing shows), Enter.", (255, 214, 0)),
                  ("", None),
                  ("Command 2:", (120, 220, 255)),
                  ("sudo systemctl daemon-reload", (255, 255, 255)),
                  ("", None),
                  ("Result: Sleep now shuts the PC down fully.", (90, 230, 110))]:
    if line: d.text((40, y), line, font=M, fill=col)
    y += 64
im.save(f"{OUT}/bazzite.png")
print("ok")
