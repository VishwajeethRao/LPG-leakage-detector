import os
from PIL import Image, ImageDraw, ImageFont

# Ensure target directory exists
os.makedirs("images", exist_ok=True)

def get_font(size, is_bold=False):
    # Try system fonts, fallback to default font
    font_names = ["arial.ttf", "arialbd.ttf" if is_bold else "arial.ttf", "DejaVuSans.ttf", "consola.ttf"]
    for name in font_names:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            pass
    return ImageFont.load_default()

# ---------------------------------------------------------
# 1. Circuit Diagram (circuit_diagram.png)
# ---------------------------------------------------------
w, h = 1000, 650
img1 = Image.new("RGB", (w, h), color="#0F172A") # Slate 900 background
draw = ImageDraw.Draw(img1)

font_title = get_font(24, is_bold=True)
font_sub = get_font(14)
font_box = get_font(16, is_bold=True)
font_pin = get_font(13)

# Title
draw.text((w//2, 30), "LPG GAS LEAKAGE DETECTOR - CIRCUIT WIRING DIAGRAM", fill="#F8FAFC", font=font_title, anchor="mm")
draw.text((w//2, 60), "Arduino UNO + MQ-2 Sensor + SIM900A GSM Module + 16x2 I2C LCD", fill="#94A3B8", font=font_sub, anchor="mm")

# Draw Component Blocks
def draw_component(rect, title, color, pins):
    x1, y1, x2, y2 = rect
    draw.rectangle([x1, y1, x2, y2], fill=color, outline="#64748B", width=2)
    draw.rectangle([x1, y1, x2, y1+35], fill="#1E293B", outline="#64748B", width=1)
    draw.text(((x1+x2)//2, y1+17), title, fill="#F8FAFC", font=font_box, anchor="mm")
    
    y_offset = y1 + 55
    for pin_name, side in pins:
        if side == "left":
            draw.text((x1 + 15, y_offset), pin_name, fill="#E2E8F0", font=font_pin, anchor="lm")
            draw.ellipse([x1-5, y_offset-4, x1+5, y_offset+4], fill="#38BDF8")
        elif side == "right":
            draw.text((x2 - 15, y_offset), pin_name, fill="#E2E8F0", font=font_pin, anchor="rm")
            draw.ellipse([x2-5, y_offset-4, x2+5, y_offset+4], fill="#38BDF8")
        y_offset += 25

# Define Blocks
# MQ-2 Sensor
draw_component([60, 110, 260, 240], "MQ-2 Gas Sensor", "#1E293B", [("VCC (5V)", "right"), ("GND", "right"), ("AO (Analog)", "right")])

# 16x2 I2C LCD
draw_component([60, 310, 260, 470], "16x2 I2C LCD", "#1E293B", [("VCC (5V)", "right"), ("GND", "right"), ("SDA", "right"), ("SCL", "right")])

# Arduino UNO
draw_component([380, 150, 620, 520], "Arduino UNO", "#0369A1", [
    ("5V", "left"), ("GND", "left"), ("A0 (Sensor Input)", "left"), ("A4 (I2C SDA)", "left"), ("A5 (I2C SCL)", "left"),
    ("Pin 10 (GSM RX)", "right"), ("Pin 11 (GSM TX)", "right"), ("GND (Common)", "right")
])

# SIM900A GSM Module
draw_component([740, 150, 940, 360], "SIM900A GSM Module", "#854D0E", [
    ("TX", "left"), ("RX", "left"), ("GND (Common)", "left"), ("VCC (External)", "right"), ("GND (External)", "right")
])

# External Power Supply
draw_component([740, 430, 940, 550], "External PSU (12V 2A)", "#991B1B", [
    ("+12V / 5V DC", "left"), ("GND", "left")
])

# Connecting Lines
def draw_wire(p1, p2, color="#38BDF8", width=2, text=""):
    draw.line([p1, p2], fill=color, width=width)
    if text:
        mid_x = (p1[0] + p2[0]) // 2
        mid_y = (p1[1] + p2[1]) // 2
        draw.text((mid_x, mid_y-8), text, fill=color, font=font_pin, anchor="mm")

# MQ2 Connections
draw_wire((260, 165), (380, 205), "#EF4444") # VCC
draw_wire((260, 190), (380, 230), "#64748B") # GND
draw_wire((260, 215), (380, 255), "#10B981", text="AO -> A0") # AO

# LCD Connections
draw_wire((260, 365), (380, 205), "#EF4444") # VCC
draw_wire((260, 390), (380, 230), "#64748B") # GND
draw_wire((260, 415), (380, 280), "#F59E0B", text="SDA -> A4")
draw_wire((260, 440), (380, 305), "#8B5CF6", text="SCL -> A5")

# GSM Connections
draw_wire((740, 205), (620, 330), "#06B6D4", text="TX -> Pin 10")
draw_wire((740, 230), (620, 355), "#EC4899", text="RX -> Pin 11")
draw_wire((740, 255), (620, 380), "#64748B", text="GND Common")

# PSU to GSM
draw_wire((740, 485), (940, 280), "#EF4444", text="12V 2A Power")
draw_wire((740, 510), (940, 305), "#64748B", text="PSU GND")

# Save Circuit Diagram
img1.save("images/circuit_diagram.png")
print("Saved images/circuit_diagram.png")

# ---------------------------------------------------------
# 2. Prototype Layout Graphic (prototype.jpg)
# ---------------------------------------------------------
img2 = Image.new("RGB", (1000, 650), color="#1E293B")
draw2 = ImageDraw.Draw(img2)

draw2.text((500, 35), "LPG GAS LEAKAGE DETECTOR SYSTEM - PROTOTYPE LAYOUT", fill="#F8FAFC", font=font_title, anchor="mm")
draw2.text((500, 65), "Complete Hardware Assembly & Module Placement", fill="#94A3B8", font=font_sub, anchor="mm")

# Wood / Workbench board representation
draw2.rectangle([40, 100, 960, 600], fill="#0F172A", outline="#334155", width=3)

# Board labels and mockups
# Arduino UNO Board
draw2.rectangle([80, 150, 320, 400], fill="#0284C7", outline="#38BDF8", width=2)
draw2.text((200, 180), "Arduino UNO R3", fill="#FFFFFF", font=font_box, anchor="mm")
draw2.rectangle([100, 220, 150, 280], fill="#94A3B8") # USB Connector
draw2.text((125, 250), "USB", fill="#0F172A", font=font_pin, anchor="mm")
draw2.rectangle([100, 320, 140, 370], fill="#1E293B") # Power Jack
draw2.text((120, 345), "DC", fill="#FFFFFF", font=font_pin, anchor="mm")
draw2.rectangle([180, 240, 300, 380], fill="#0369A1") # ATmega328P area

# MQ-2 Sensor Module
draw2.rectangle([400, 150, 580, 330], fill="#1E293B", outline="#10B981", width=2)
draw2.ellipse([440, 180, 540, 280], fill="#475569", outline="#10B981", width=3) # Sensor mesh
draw2.text((490, 230), "MQ-2", fill="#FFFFFF", font=font_box, anchor="mm")
draw2.text((490, 305), "Gas Sensor", fill="#10B981", font=font_pin, anchor="mm")

# SIM900A GSM Module
draw2.rectangle([660, 150, 920, 420], fill="#78350F", outline="#F59E0B", width=2)
draw2.text((790, 180), "SIM900A GSM Module", fill="#FFFFFF", font=font_box, anchor="mm")
draw2.rectangle([680, 210, 780, 320], fill="#1E293B", outline="#94A3B8") # SIM Slot
draw2.text((730, 265), "SIM Card", fill="#F59E0B", font=font_pin, anchor="mm")
draw2.rectangle([880, 120, 900, 250], fill="#000000") # GSM Antenna
draw2.text((890, 110), "Antenna", fill="#CBD5E1", font=font_pin, anchor="mm")

# 16x2 I2C LCD Display Module
draw2.rectangle([200, 440, 600, 570], fill="#15803D", outline="#22C55E", width=2) # Green PCB
draw2.rectangle([230, 460, 570, 540], fill="#0284C7", outline="#BAE6FD", width=2) # LCD Screen
draw2.text((400, 485), "Gas Value: 245   ", fill="#FFFFFF", font=font_box, anchor="mm")
draw2.text((400, 515), "SAFE            ", fill="#00FF00", font=font_box, anchor="mm")

# Power Supply Module
draw2.rectangle([660, 460, 920, 570], fill="#991B1B", outline="#FCA5A5", width=2)
draw2.text((790, 500), "External Power Supply", fill="#FFFFFF", font=font_box, anchor="mm")
draw2.text((790, 530), "12V 2A DC Adapter", fill="#FCA5A5", font=font_pin, anchor="mm")

# Save Prototype
img2.save("images/prototype.jpg")
print("Saved images/prototype.jpg")

# ---------------------------------------------------------
# 3. LCD Display Detail (lcd_display.jpg)
# ---------------------------------------------------------
img3 = Image.new("RGB", (800, 450), color="#020617")
draw3 = ImageDraw.Draw(img3)

draw3.text((400, 30), "16x2 I2C LCD DISPLAY IN WARNING STATE", fill="#F8FAFC", font=font_title, anchor="mm")

# LCD Outer Bezel
draw3.rectangle([80, 80, 720, 380], fill="#0F172A", outline="#475569", width=4)
# PCB Frame
draw3.rectangle([100, 100, 700, 360], fill="#166534", outline="#22C55E", width=3)
# LCD Glass Screen (Blue backlight)
draw3.rectangle([140, 130, 660, 330], fill="#1D4ED8", outline="#60A5FA", width=3)

font_lcd = get_font(28, is_bold=True)

# LCD Character Grid Effect / Lines
draw3.text((170, 180), "Gas Value: 520", fill="#FFFFFF", font=font_lcd)
draw3.text((170, 240), "GAS DETECTED!", fill="#FACC15", font=font_lcd)

# Screws on PCB corners
for cx, cy in [(120, 120), (680, 120), (120, 340), (680, 340)]:
    draw3.ellipse([cx-8, cy-8, cx+8, cy+8], fill="#94A3B8")

img3.save("images/lcd_display.jpg")
print("Saved images/lcd_display.jpg")
