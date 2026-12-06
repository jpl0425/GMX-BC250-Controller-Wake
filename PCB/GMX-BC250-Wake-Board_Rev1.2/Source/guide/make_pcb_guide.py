"""GMX BC-250 Wake Board Rev 1.2 - PCB build + install guide (Option A and Option B fully separate)."""
import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, KeepTogether, Flowable)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from PIL import Image as PILImage

pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVM", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"))
addMapping("DV", 0, 0, "DV"); addMapping("DV", 1, 0, "DVB"); addMapping("DV", 0, 1, "DV"); addMapping("DV", 1, 1, "DVB")

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "img")
REN = "/home/claude/pcb/renders/GMX-BC250-Wake-Board_Rev1.2_"
OUT = os.path.join(HERE, "GMX-BC250-Wake-Board_Rev1.2_Build_Guide.pdf")

ss = getSampleStyleSheet()
B = ParagraphStyle("B", parent=ss["Normal"], fontName="DV", fontSize=12, leading=16, spaceAfter=4)
SMALL = ParagraphStyle("S", parent=B, fontSize=10.5, leading=14)
H1 = ParagraphStyle("H1", parent=B, fontName="DVB", fontSize=22, leading=27, spaceAfter=8, textColor=colors.HexColor("#1F4E3D"))
H2 = ParagraphStyle("H2", parent=B, fontName="DVB", fontSize=16, leading=21, spaceAfter=6, textColor=colors.HexColor("#263238"))
TITLE = ParagraphStyle("T", parent=B, fontName="DVB", fontSize=26, leading=32, alignment=1, spaceAfter=4)
SUB = ParagraphStyle("Sub", parent=B, fontSize=13, alignment=1, textColor=colors.HexColor("#455A64"))
CELL = ParagraphStyle("cell", parent=B, fontSize=11, leading=14, spaceAfter=0)
CELLB = ParagraphStyle("cellb", parent=CELL, fontName="DVB")
STEP = ParagraphStyle("step", parent=B, leftIndent=20, firstLineIndent=-20, spaceAfter=4)
W = letter[0] - 1.2 * inch
PAGES = {}

class Anchor(Flowable):
    def __init__(self, name): super().__init__(); self.name = name; self.width = self.height = 0
    def draw(self): PAGES[self.name] = self.canv.getPageNumber()

def pg(n): return str(PAGES.get(n, "?"))
def P(t, s=B): return Paragraph(t, s)
def steps(items): return [P(f"<b>{i+1}.</b>&nbsp;&nbsp;{t}", STEP) for i, t in enumerate(items)]
def img(path, maxh):
    w, h = PILImage.open(path).size
    sc = min(W / w, maxh / h)
    return Image(path, width=w * sc, height=h * sc)
def box(t, bg="#FFF8E1", edge="#F9A825"):
    tb = Table([[P(t, CELL)]], colWidths=[W])
    tb.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg)), ("BOX", (0, 0), (-1, -1), 1.5, colors.HexColor(edge)),
                            ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                            ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    return tb
def warn(t): return box(t, "#FFEBEE", "#C62828")
def info(t): return box(t, "#E3F2FD", "#1565C0")
def table(rows, widths):
    t = Table([[P(str(c), CELLB if r == 0 else CELL) for c in row] for r, row in enumerate(rows)], colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#B0BEC5")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#CFE8DA")),
                           ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]))
    return t
def step_page(tag, title, lines, picture, maxh=6.6 * inch, extra=None, pre=None):
    f = [P(f"{tag}.&nbsp;&nbsp;{title}", H2)] + (pre or []) + steps(lines)
    if extra: f += extra
    f += [Spacer(1, 6), img(picture, maxh)]
    return [KeepTogether(f), PageBreak()]
def I(n): return os.path.join(IMG, n)

UNPLUG = "Unplug the power supply from the wall."

def section(o):
    A = o == "A"
    s = [Anchor(o), P("Option A  -  power supply always on" if A else "Option B  -  the Pico switches the power supply", H1)]
    if A:
        s.append(P("The ATX power supply stays on all the time: its green PS_ON wire is linked to a black ground wire. "
                   "The Wake Board only presses the BC-250's power button. The BC-250's own power button keeps working."))
    else:
        s.append(P("The power supply is completely off while the PC is off. When the controller is switched on, the Wake Board "
                   "first switches the supply on (PS_ON), then presses the BC-250's power button. About 10 seconds after the PC "
                   "shuts down, the board switches the supply off again."))
        s.append(warn("<b>Know this about Option B:</b> while the supply is off, the BC-250's own power button does nothing. "
                      "To start the PC without the controller, give the Wake Board button SW1 a short press. "
                      "Don't unplug the Pico while the PC is running - the supply would switch off."))
    s += [Spacer(1, 6), P(f"Steps {o}1 to {o}16, one step per page, each with a picture. Follow them in order."), PageBreak()]

    # 1 parts
    rows = [["Ref", "Part", "LCSC #", "Qty"],
            ["-", "GMX BC-250 Wake Board Rev 1.2 PCB", "-", "1"],
            ["Q1" if A else "Q1, Q2", "BSS138LT1G N-MOSFET, SOT-23", "C82045", "1" if A else "2"],
            ["R1" if A else "R1, R2", "10k resistor, 0603 (UNI-ROYAL 0603WAF1002T5E)", "C25804", "1" if A else "2"],
            ["R3", "1k resistor, 0603 (UNI-ROYAL 0603WAF1001T5E)", "C21190", "1"],
            ["D1", "1N5819WS Schottky diode, SOD-323", "C191023", "1"],
            ["SW1", "TS-1187A-B-A-B push button, 5.1 mm SMD", "C318884", "1"],
            ["J1, J2", "1x20 female socket, 2.54 mm (ZHOURI PM2.54-1*20)", "C5224030", "2"],
            ["-", "Raspberry Pi Pico W or Pico 2 W, with male pin headers fitted", "-", "1"],
            ["-", "24-pin ATX EXTENSION cable with colour-coded wires", "-", "1"],
            ["-", "Hook-up wire (purple, black, orange, yellow" + ("" if A else ", green") + "), 1 female Dupont lead, heat-shrink", "-", "-"]]
    pre = [table(rows, [0.8 * inch, 4.4 * inch, 1.1 * inch, W - 6.3 * inch]), Spacer(1, 4)]
    if A: pre.append(warn("<b>Option A:</b> do NOT fit Q2 or R2. Pad J5 gets no wire."))
    s += step_page(f"{o}1", "Get the parts", [], I(f"{o}01_Board.png"), 4.6 * inch, pre=pre)
    # 2 SMD
    s += step_page(f"{o}2", "Solder the small parts", [
        "Solder each part on the TOP side, on the pads next to its printed label.",
        "<b>D1:</b> the diode's printed band (stripe) goes toward the RIGHT edge of the board.",
        ("<b>Q1:</b>" if A else "<b>Q1 and Q2:</b>") + " 3 legs - the single leg points UP, toward the wire pads. The printed dot marks pin 1.",
        "R1" + (", R3" if A else ", R2, R3") + " and SW1 can go either way round." + (" Leave Q2 and R2 empty." if A else "")],
        I(f"{o}03_SMD.png"))
    # 3 sockets
    s += step_page(f"{o}3", "Solder the Pico sockets J1 and J2", [
        "Push both 20-pin sockets into J1 and J2 from the TOP side.",
        "Tip: plug the Pico into both sockets now - it holds them straight while you solder.",
        "Turn the board over and solder all 40 pins from the BOTTOM side. Then pull the Pico out again."],
        I(f"{o}04_Sockets.png"))
    # 4 flash
    s += step_page(f"{o}4", "Flash the firmware onto the Pico", [
        "Pico on its own (not in the board). Hold its white BOOTSEL button.",
        "While holding it, plug the Pico into your computer with a micro-USB DATA cable. Let go.",
        "A new drive appears: <b>RPI-RP2</b> (Pico W) or <b>RP2350</b> (Pico 2 W).",
        "Drag the matching file from the <b>Firmware</b> folder onto it: <b>GMX-BC250-Wake_Rev1_PicoW.uf2</b> for a Pico W, "
        "<b>GMX-BC250-Wake_Rev1_Pico2W.uf2</b> for a Pico 2 W. The drive closes by itself = done."], I("flash.png"), 6.4 * inch)
    # 5 teach
    s += step_page(f"{o}5", "Teach the Pico your controller", [
        "Pico still on USB only. LED: double flash every 2 s = running, no controller saved yet.",
        "Hold BOOTSEL 5-10 seconds, then let go: fast blinking = learn mode (30 s).",
        "Hold the Xbox Series X|S controller next to the Pico and switch it on with its centre button. 3 long blinks = saved.",
        "Switch the controller off (hold the centre button about 6 s). Wait 30 s, switch it on: the Pico LED goes solid. "
        "About 21 s later one long flash = correct (no PC connected yet).",
        "Unplug the Pico from USB."], I("teach.png"), 6.4 * inch)
    # 6 plug pico
    s += step_page(f"{o}6", "Plug the Pico into the Wake Board", [
        "Parts side UP (you can see the BOOTSEL button).",
        "USB socket at the RIGHT edge of the board, next to D1.",
        "Check that all 40 pins are in the sockets and none hang outside."], I(f"{o}07_Pico.png"))
    # 7 AUTO_PWRON1
    s += step_page(f"{o}7", "BC-250: set the AUTO_PWRON1 jumper to pins 2-3", [
        UNPLUG, "Find AUTO_PWRON1 on the top of the BC-250, near the coin battery.",
        "Put the jumper on the two pins FARTHEST from the small printed triangle (pins 2-3). "
        "The BC-250 then waits for its power button instead of starting by itself.", "Leave CLRCMOS1 alone."],
        I("autopwron.png"), 6.4 * inch)
    # 8 ATX extension
    if A:
        s += step_page("A8", "Tap into the ATX extension cable", [
            UNPLUG + " Plug its 24-pin plug into the extension cable. The extension's far end is not used.",
            "PURPLE wire (+5VSB): splice on a purple wire for J8.",
            "BLACK wire (any black = ground): splice on a black wire for J7.",
            "GREEN wire (PS_ON): link it to a BLACK wire with a short wire. This keeps the supply on.",
            "Cover every splice with heat-shrink."], I("A_atx.png"), 6.2 * inch)
    else:
        s += step_page("B8", "Tap into the ATX extension cable", [
            UNPLUG + " Plug its 24-pin plug into the extension cable. The extension's far end is not used.",
            "PURPLE wire (+5VSB): splice on a purple wire for J8.",
            "BLACK wire (any black = ground): splice on a black wire for J7.",
            "GREEN wire (PS_ON): splice on a green wire for J5. Do NOT link green to black.",
            "Cover every splice with heat-shrink."], I("B_atx.png"), 6.2 * inch)
    # 9 solder ATX wires
    s += step_page(f"{o}9", "Solder the power-supply wires to the Wake Board", [
        "Power supply unplugged.",
        "PURPLE wire into pad <b>J8 +5VSB</b>. BLACK wire into pad <b>J7 GND</b>." + ("" if A else " GREEN wire into pad <b>J5 PS_ON</b>."),
        "Push each wire through its pad from the top and solder it on the bottom.",
        ("Pad J5 stays empty in Option A. " if A else "") + "J3, J4 and J6 are wired in the next steps."],
        I(f"{o}_pads.png"), 6.2 * inch)
    # 10 meter power button
    s += step_page(f"{o}10", "BC-250: find the power-button pad with the meter", [
        "BC-250 bottom side, rear corner behind the two clear light-pipe buttons.",
        ("Plug the power supply in, BC-250 off. Meter on DC volts." if A else
         "The supply must be on for this test: temporarily link the GREEN wire to a BLACK wire on the extension cable. "
         "Plug the supply in, BC-250 off. Meter on DC volts."),
        "Black probe on the ground pad. Red probe on the thin pin up-left of the round copper 'X' pad.",
        "Have a helper hold the BC-250 power button: the pin drops to 0 V while it is held (the PC will start - shut it down afterwards).",
        UNPLUG + ("" if A else " Remove the temporary green-black link.")], I("meter_pwr.png"), 6.0 * inch)
    # 11 solder J6/J3
    s += step_page(f"{o}11", "Solder the power-button and ground wires", [
        "Power supply unplugged.",
        f"ORANGE wire: from the power-button pad you found in step {o}10 to pad <b>J6 PWR BTN</b>.",
        "BLACK wire: from the BC-250 ground pad (big leg at the board edge, left of the stacked USB) to pad <b>J3 GND</b>.",
        "Glue or tape the wires down so they can't pull the pads off."], I("solder_pwr.png"), 6.6 * inch)
    # 12 meter TPMS1
    s += step_page(f"{o}12", "BC-250: find TPMS1 pin 9 with the meter", [
        "BC-250 top side, TPMS1 header next to the Ethernet jack.",
        "Find the missing pin in the row nearest the 'TPMS1' label. Same row, toward the triangle: skip one pin, the next is pin 9.",
        "Black probe on any ground (a black wire on the extension cable). Red probe on pin 9.",
        ("Plug the supply in. PC off: reads 0 V. Turn the PC on with the BC-250's own power button: about 3.3 V. Shut the PC down, unplug the supply." if A else
         "Temporarily link GREEN to BLACK on the extension cable and plug the supply in. PC off: 0 V. Press the BC-250's own "
         "power button: about 3.3 V. Shut the PC down, unplug the supply, remove the link."),
        "3.3 V while the PC is off = wrong pin. Pin 15, right after the gap, is always 3.3 V."],
        I("meter_tpms.png"), 5.4 * inch,
        extra=[warn("<b>Only connect pin 9 if it reads about 3.3 V with the PC on.</b> If it reads 5 V, stop - the Pico input "
                    "is not made for 5 V.")])
    # 13 connect
    s += step_page(f"{o}13", "Connect TPMS1 pin 9 to J4", [
        "Power supply unplugged.",
        "Push the female Dupont lead onto pin 9 only.",
        "Solder its other end (YELLOW) into pad <b>J4 PC ON</b>."], I("connect_tpms.png"), 6.4 * inch)
    # 14 check
    s += step_page(f"{o}14", "Check every wire against the wiring diagram", [
        "Go down the list on the right of the picture and touch each wire end.",
        ("Option A: J5 is empty, and green is linked to black on the extension cable." if A else
         "Option B: green goes to J5, and green is NOT linked to black anywhere."),
        "Only when everything matches: plug the power supply back into the wall."],
        f"/home/claude/pcb/renders/GMX-BC250-Wake-Board_Rev1.2_Wiring_Option{o}.png", 7.0 * inch)
    # 15 bazzite
    s += step_page(f"{o}15", "Bazzite: make 'Sleep' shut down instead", [
        "The BC-250 can't wake from sleep, so 'Sleep' must do a normal shutdown.",
        ("Start the PC with the BC-250's own power button or a short press on SW1." if A else
         "Start the PC with a short press on SW1 (the Wake Board's push button)."),
        "Go to Desktop Mode, open Konsole and type the two commands in the picture. It asks for your password; nothing shows while you type.",
        "To undo later: <font name='DVM'>sudo rm /etc/systemd/system/suspend.target</font> then <font name='DVM'>sudo systemctl daemon-reload</font>"],
        I("bazzite.png"), 5.0 * inch)
    # 16 test
    s += step_page(f"{o}16", "First real test", [
        "Power supply plugged in, BC-250 off. If the PC was just shut down, wait 60 seconds.",
        "Switch the controller on: the Pico LED goes solid and the BC-250 starts about " + "1.5 seconds" + " later.",
        "When Bazzite is up, the controller connects to it as normal. If the controller switched itself off while the PC booted, press its centre button again.",
        "The power supply stays on all the time - normal for Option A." if A else
        "After you shut the PC down, the power supply switches off about 10 seconds later."],
        I(f"{o}07_Pico.png"), 5.6 * inch,
        extra=[info(f"<b>Done.</b> Buttons, LED meanings and troubleshooting: page {pg('REF')}. "
                    "To fit the board in the 3D-printed shell, see GMX-BC250-Wake-Board-Shell_Rev1_Guide.pdf in the Docs folder.")])
    return s

def build():
    s = [Spacer(1, 4), P("GMX BC-250 Wake Board", TITLE),
         P("PCB build and install guide  -  board Rev 1.2  -  firmware Rev 1  -  GMX-Mods", SUB), Spacer(1, 8),
         img(I("cover.png"), 3.2 * inch), Spacer(1, 6),
         P("Turns an AMD BC-250 running Bazzite <b>on</b> when you switch on an <b>Xbox Series X|S controller</b>. A Raspberry Pi "
           "Pico W or Pico 2 W on the Wake Board, powered from the ATX supply's always-on +5VSB wire, listens for the controller "
           "and presses the BC-250's power button. The controller still connects to the BC-250 itself, as before."),
         Spacer(1, 6), P("Choose ONE option", H2)]
    opt = Table([
        [P("<b>OPTION A</b><br/>Power supply always on", CELLB), P("<b>OPTION B</b><br/>Pico switches the power supply", CELLB)],
        [P("- Green PS_ON linked to black: supply always on.<br/>- Board presses the BC-250 power button only.<br/>"
           "- BC-250's own power button still works.<br/>- Q2, R2 not fitted; J5 empty.", CELL),
         P("- Supply fully off while the PC is off.<br/>- Board switches PS_ON, then presses the power button.<br/>"
           "- While off, use SW1 on the board to start the PC.<br/>- All parts fitted.", CELL)],
        [P(f"<b>Go to page {pg('A')}</b>  (steps A1 - A16)", CELLB), P(f"<b>Go to page {pg('B')}</b>  (steps B1 - B16)", CELLB)]],
        colWidths=[W / 2, W / 2])
    opt.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#4E7D66")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                             ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#E8F5E9")), ("BACKGROUND", (1, 0), (1, 0), colors.HexColor("#E3F2FD")),
                             ("BACKGROUND", (0, 2), (-1, 2), colors.HexColor("#FFF8E1")),
                             ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6), ("LEFTPADDING", (0, 0), (-1, -1), 8)]))
    s += [opt, Spacer(1, 6), P(f"Each option is complete on its own - follow only your option's section. "
                               f"Reference (buttons, LED, troubleshooting): page {pg('REF')}.", SMALL), PageBreak()]
    s += section("A") + section("B")
    s += [Anchor("REF"), P("Reference", H1), P("Buttons (SW1 on the board, or BOOTSEL on the Pico)", H2),
          table([["Button", "Hold, then release", "Does"],
                 ["SW1", "short press (under 3 s), PC off", "Starts the PC"],
                 ["SW1", "short press (under 3 s), PC on", "Presses the BC-250 power button for 0.5 s (normal shutdown)"],
                 ["SW1 or BOOTSEL", "5 - 10 seconds", "Learn mode (teach a controller)"],
                 ["SW1 or BOOTSEL", "over 10 seconds", "Forget all saved controllers"],
                 ["SW1", "short press during learn mode", "Cancels learn mode"]], [1.6 * inch, 2.4 * inch, W - 4.0 * inch]),
          P("SW1 works the same in Option A and Option B. A hold of 3 - 5 seconds does nothing. "
            "Up to 4 controllers can be saved; a 5th replaces the oldest.", SMALL),
          Spacer(1, 6), P("Pico LED", H2),
          table([["LED", "Meaning"],
                 ["Double flash every 2 s", "Running, no controller saved yet"],
                 ["Short flash every 2 s", "Listening for saved controllers (PC off)"],
                 ["Solid on", "PC is on, or the wake sequence is running"],
                 ["Fast blinking", "Learn mode (up to 30 s)"],
                 ["3 long blinks", "Controller saved"],
                 ["6 quick blinks", "All saved controllers forgotten"],
                 ["One long 2-second flash", "Learn mode found nothing, or wake failed (no 'PC is on' signal)"]], [2.4 * inch, W - 2.4 * inch]),
          Spacer(1, 6), P("Troubleshooting", H2),
          table([["Problem", "Check"],
                 ["Pico LED does nothing", "Purple wire on J8 and black on J7? D1 band toward the right edge? Correct .uf2 for your Pico?"],
                 ["Learn mode ends with a long flash", "Controller right next to the Pico, switched on normally (not pairing mode)."],
                 ["LED goes solid but the PC doesn't start", "AUTO_PWRON1 on pins 2-3? Orange wire on the right pad (redo the meter test)? "
                  "Q1 single leg pointing up? Option B: Q2 fitted, green on J5, no green-black link?"],
                 ["PC starts, then a long flash after 20 s", "'PC is on' signal missing: Dupont lead on TPMS1 pin 9, yellow wire on J4, R3 fitted."],
                 ["Option B: PC dies a few seconds after starting", "Same as above - without the 'PC is on' signal the Pico switches the supply off again."],
                 ["PC turns back on right after shutdown", "The controller is ignored for 60 s after shutdown - switch it off when you shut down."],
                 ["Anything else", "Open a serial monitor at 115200 baud on the Pico's USB port - it prints every step it takes."]],
                [2.4 * inch, W - 2.4 * inch])]
    return s

def footer(c, d):
    c.saveState(); c.setFont("DV", 9); c.setFillColor(colors.HexColor("#78909C"))
    c.drawString(0.6 * inch, 0.42 * inch, "GMX BC-250 Wake Board Rev 1.2  -  build guide  -  GMX-Mods")
    c.drawRightString(letter[0] - 0.6 * inch, 0.42 * inch, f"Page {d.page}")
    c.restoreState()

def make():
    doc = SimpleDocTemplate(OUT, pagesize=letter, leftMargin=0.6 * inch, rightMargin=0.6 * inch, topMargin=0.5 * inch,
                            bottomMargin=0.65 * inch, title="GMX BC-250 Wake Board Rev 1.2 - build guide", author="GMX-Mods")
    doc.build(build(), onFirstPage=footer, onLaterPages=footer)

make(); first = dict(PAGES); make()
assert first == PAGES, (first, PAGES)
print(OUT, PAGES)
