import os
import math
from PIL import Image, ImageDraw, ImageFilter

out_dir = "/Users/rahulpannati/Downloads/AI Agents Practice/ManaOoru/assets/models/vehicles/telangana_auto_rickshaw"
os.makedirs(out_dir, exist_ok=True)

W, H = 1024, 1024

# -------------------------------------------------------------
# 1. BASECOLOR MAP (1024x1024)
# -------------------------------------------------------------
img_base = Image.new("RGBA", (W, H), (20, 20, 20, 255))
draw = ImageDraw.Draw(img_base)

# QUADRANT 1: Top-Left (0..512, 0..512) -> Yellow Paint & Telugu Visor Banner
for y in range(0, 512):
    grad = int(math.sin(y / 512.0 * math.pi) * 15)
    r = min(255, 245 + grad)
    g = min(255, 185 + grad)
    b = 10
    draw.line([(0, y), (512, y)], fill=(r, g, b, 255))

# Authentic Telugu Sun-Visor Banner: "మా ఊరు గోదావరిఖని" (y: 25 to 115)
draw.rectangle([(10, 25), (502, 115)], fill=(75, 12, 15, 255)) # Maroon background
draw.line([(10, 25), (502, 25)], fill=(235, 195, 45, 255), width=3) # Gold border
draw.line([(10, 115), (502, 115)], fill=(235, 195, 45, 255), width=3)
draw.line([(10, 70), (502, 70)], fill=(215, 165, 30, 255), width=1)

# Stylized Telugu banner lettering: MANA OORU GODAVARIKHANI
draw.text((35, 40), "MANA OORU - GODAVARIKHANI", fill=(255, 220, 70, 255))
draw.text((70, 80), "మా ఊరు గోదావరిఖని", fill=(255, 235, 90, 255))

# License Plates: "TS 22 A 4852" (y: 130 to 190)
# Yellow commercial plate with black bold text
draw.rectangle([(20, 135), (240, 185)], fill=(245, 205, 30, 255), outline=(15, 15, 15, 255), width=2)
draw.text((35, 148), "TS 22 A 4852", fill=(10, 10, 10, 255))

# Analog Speedometer Dial Face (y: 210 to 360, x: 20 to 170)
draw.ellipse([(20, 210), (170, 360)], fill=(235, 238, 242, 255), outline=(20, 20, 20, 255), width=4)
draw.ellipse([(35, 225), (155, 345)], outline=(60, 60, 65, 255), width=2)
# Speed ticks (0 to 60)
for ang in range(-120, 121, 30):
    rad = math.radians(ang - 90)
    tx1 = 95 + math.cos(rad) * 50
    ty1 = 285 + math.sin(rad) * 50
    tx2 = 95 + math.cos(rad) * 60
    ty2 = 285 + math.sin(rad) * 60
    draw.line([(tx1, ty1), (tx2, ty2)], fill=(20, 20, 20, 255), width=2)
draw.text((75, 255), "km/h", fill=(40, 40, 40, 255))
draw.text((70, 310), "04852", fill=(10, 10, 10, 255)) # Odometer
# Speedometer Red Needle pointing at 35 km/h
draw.line([(95, 285), (135, 255)], fill=(225, 25, 15, 255), width=3)
draw.ellipse([(90, 280), (100, 290)], fill=(20, 20, 20, 255))

# Ignition Keyhole & Switches (x: 200..350, y: 220..320)
draw.rectangle([(200, 220), (350, 320)], fill=(30, 30, 32, 255))
draw.ellipse([(225, 245), (265, 285)], fill=(180, 185, 190, 255), outline=(10, 10, 10, 255), width=2)
draw.line([(245, 250), (245, 280)], fill=(10, 10, 10, 255), width=4) # Key slot
# Dangling Lucky Charm (Red/Yellow lemon-chilli evil eye protector!)
draw.line([(245, 280), (245, 315)], fill=(220, 20, 20, 255), width=2)
draw.ellipse([(238, 305), (252, 318)], fill=(240, 210, 20, 255)) # Lemon charm


# QUADRANT 2: Top-Right (512..1024, 0..512) -> Weathered Canvas Canopy
for y in range(0, 512):
    noise = (y % 4) * 3
    draw.line([(512, y), (1024, y)], fill=(30 + noise, 29 + noise, 28 + noise, 255))

for x in range(512, 1024, 4):
    shade = 26 + (x % 3) * 2
    draw.line([(x, 0), (x, 512)], fill=(shade, shade, shade, 120))

# Longitudinal Seam Stitch Lines
for sx in [640, 768, 896]:
    draw.line([(sx - 1, 0), (sx - 1, 512)], fill=(12, 12, 12, 255), width=2)
    draw.line([(sx + 2, 0), (sx + 2, 512)], fill=(50, 50, 48, 255), width=1)
    for sy in range(4, 512, 10):
        draw.line([(sx, sy), (sx, sy + 5)], fill=(120, 115, 100, 255), width=2)

# Leather Straps & Buckles for Rolled Rain Curtains
for lx in [530, 580]:
    draw.rectangle([(lx, 380), (lx + 28, 500)], fill=(90, 48, 22, 255))
    draw.rectangle([(lx + 2, 430), (lx + 26, 450)], outline=(210, 190, 80, 255), width=3)
    draw.line([(lx + 14, 430), (lx + 14, 450)], fill=(210, 190, 80, 255), width=2)


# QUADRANT 3: Bottom-Left (0..512, 512..1024) -> Deep Black Metal & Signals
draw.rectangle([(0, 512), (512, 1024)], fill=(20, 20, 22, 255))

# Subtle road dust at bottom
for y in range(850, 1024):
    dust_alpha = int((y - 850) / 174.0 * 45)
    draw.line([(0, y), (512, y)], fill=(65, 52, 40, dust_alpha))

# Mudflap White Safety Chevrons (x: 20..140, y: 880..1010)
draw.rectangle([(20, 880), (140, 1010)], fill=(15, 15, 15, 255))
# White diagonal chevron stripes
for cy in range(890, 1000, 25):
    draw.polygon([(30, cy + 15), (80, cy), (130, cy + 15), (130, cy + 25), (80, cy + 10), (30, cy + 25)], fill=(235, 240, 245, 255))

# Golden Floral Decals
draw.ellipse([(80, 560), (160, 640)], outline=(225, 185, 45, 255), width=3)
draw.arc([(50, 570), (190, 630)], start=30, end=150, fill=(225, 185, 45, 255), width=3)
draw.arc([(50, 570), (190, 630)], start=210, end=330, fill=(225, 185, 45, 255), width=3)
draw.text((70, 595), "SHUBH", fill=(245, 205, 50, 255))

# Rear Bumper Telugu Quote: "చూసి రారా మేధావి" (x: 180..480, y: 560..620)
draw.rectangle([(180, 560), (480, 620)], fill=(10, 10, 12, 255), outline=(225, 185, 40, 255), width=1)
draw.text((210, 575), "చూసి రారా మేధావి", fill=(245, 215, 55, 255))
draw.text((220, 595), "KEEP SAFE DISTANCE", fill=(235, 240, 245, 255))

# Amber Turn Indicator Lenses (x: 20..140, y: 700..770)
draw.rectangle([(20, 700), (140, 770)], fill=(235, 120, 10, 255))
for ix in range(25, 135, 10):
    draw.line([(ix, 700), (ix, 770)], fill=(255, 165, 30, 255), width=2)
for iy in range(705, 765, 10):
    draw.line([(20, iy), (140, iy)], fill=(200, 90, 5, 255), width=1)

# Rear Red Taillight Lenses (x: 160..280, y: 700..770)
draw.rectangle([(160, 700), (280, 770)], fill=(185, 15, 12, 255))
draw.ellipse([(190, 705), (250, 765)], outline=(245, 60, 45, 255), width=3)
draw.ellipse([(205, 720), (235, 750)], fill=(255, 90, 70, 255))

# Digital Fare Meter Face (x: 300..480, y: 700..840)
draw.rectangle([(300, 700), (480, 840)], fill=(15, 15, 18, 255))
draw.rectangle([(304, 704), (476, 836)], outline=(80, 80, 85, 255), width=2)
draw.rectangle([(320, 725), (460, 785)], fill=(5, 12, 8, 255))
draw.text((330, 735), "FARE  Rs 35.00", fill=(255, 40, 30, 255))
draw.text((330, 760), "HIRED - GDK", fill=(255, 190, 30, 255))


# QUADRANT 4: Bottom-Right (512..1024, 512..1024) -> Seats, Chrome, Rims & Tyres
# Ribbed Leather Seating (x: 512..768, y: 512..768)
draw.rectangle([(512, 512), (768, 768)], fill=(24, 24, 26, 255))
for rx in range(512, 768, 24):
    draw.rectangle([(rx, 512), (rx + 22, 768)], fill=(32, 32, 35, 255))
    draw.line([(rx, 512), (rx, 768)], fill=(12, 12, 14, 255), width=2)
    draw.line([(rx + 11, 512), (rx + 11, 768)], fill=(48, 48, 52, 255), width=2)

# Polished Chrome Sheen (x: 768..1024, y: 512..660)
for y in range(512, 660):
    val = int(math.sin((y - 512) / 148.0 * math.pi * 3) * 60) + 185
    draw.line([(768, y), (1024, y)], fill=(val, val, min(255, val + 10), 255))

# Headlight Fluted Glass Lens (x: 768..1024, y: 660..768)
draw.rectangle([(768, 660), (1024, 768)], fill=(225, 235, 240, 255))
for fx in range(774, 1020, 8):
    draw.line([(fx, 660), (fx, 768)], fill=(185, 205, 215, 255), width=3)
    draw.line([(fx + 2, 660), (fx + 2, 768)], fill=(255, 255, 255, 255), width=1)

# Tyre Tread Rubber (x: 512..768, y: 768..1024)
draw.rectangle([(512, 768), (768, 1024)], fill=(28, 28, 28, 255))
for ty in range(772, 1024, 16):
    draw.rectangle([(516, ty), (764, ty + 10)], fill=(38, 38, 38, 255))
    draw.line([(516, ty + 5), (764, ty + 5)], fill=(15, 15, 15, 255), width=2)

# Pressed Steel Rim & Hub (x: 768..1024, y: 768..1024)
draw.rectangle([(768, 768), (1024, 1024)], fill=(180, 185, 190, 255))
draw.ellipse([(788, 788), (1004, 1004)], outline=(130, 135, 140, 255), width=8)
draw.ellipse([(838, 838), (954, 954)], fill=(150, 155, 160, 255))
draw.ellipse([(876, 876), (916, 916)], fill=(90, 95, 100, 255))
for angle in [0, 90, 180, 270]:
    rad = math.radians(angle)
    lx = 896 + int(math.cos(rad) * 42)
    ly = 896 + int(math.sin(rad) * 42)
    draw.ellipse([(lx - 7, ly - 7), (lx + 7, ly + 7)], fill=(225, 230, 235, 255), outline=(70, 75, 80, 255), width=2)

base_path = os.path.join(out_dir, "auto_rickshaw_basecolor.png")
img_base.save(base_path, quality=95)
print("Saved upgraded BaseColor to", base_path)


# -------------------------------------------------------------
# 2. NORMAL MAP
# -------------------------------------------------------------
img_norm = Image.new("RGB", (W, H), (128, 128, 255))
draw_n = ImageDraw.Draw(img_norm)

# Speedometer dial bezel ring
draw_n.ellipse([(20, 210), (170, 360)], outline=(180, 128, 255), width=4)

# Ribbed creases for Seats
for rx in range(512, 768, 24):
    draw_n.line([(rx, 512), (rx, 768)], fill=(70, 128, 255), width=2)
    draw_n.line([(rx + 20, 512), (rx + 20, 768)], fill=(185, 128, 255), width=2)

# Headlight fluted ridges
for fx in range(774, 1020, 8):
    draw_n.line([(fx, 660), (fx, 768)], fill=(85, 128, 255), width=2)
    draw_n.line([(fx + 3, 660), (fx + 3, 768)], fill=(175, 128, 255), width=2)

# Canvas Seam normals
for sx in [640, 768, 896]:
    draw_n.line([(sx - 1, 0), (sx - 1, 512)], fill=(80, 128, 255), width=2)
    draw_n.line([(sx + 2, 0), (sx + 2, 512)], fill=(175, 128, 255), width=2)

# Tyre tread bumps
for ty in range(772, 1024, 16):
    draw_n.line([(512, ty), (768, ty)], fill=(128, 80, 255), width=2)
    draw_n.line([(512, ty + 8), (768, ty + 8)], fill=(128, 175, 255), width=2)

img_norm = img_norm.filter(ImageFilter.GaussianBlur(radius=0.7))
norm_path = os.path.join(out_dir, "auto_rickshaw_normal.png")
img_norm.save(norm_path)
print("Saved upgraded Normal map to", norm_path)


# -------------------------------------------------------------
# 3. ORM MAP
# -------------------------------------------------------------
img_orm = Image.new("RGB", (W, H), (255, 128, 0))
draw_o = ImageDraw.Draw(img_orm)

# Yellow Paint
draw_o.rectangle([(0, 0), (512, 512)], fill=(255, 76, 13))
# Speedometer glass: Roughness 0.05
draw_o.ellipse([(20, 210), (170, 360)], fill=(255, 12, 10))

# Canvas Canopy
draw_o.rectangle([(512, 0), (1024, 512)], fill=(245, 217, 0))

# Black Metal & Fenders
draw_o.rectangle([(0, 512), (512, 1024)], fill=(250, 115, 178))

# Sub-regions
draw_o.rectangle([(512, 512), (768, 768)], fill=(230, 140, 0))    # Seats
draw_o.rectangle([(768, 512), (1024, 660)], fill=(255, 25, 250))   # Chrome
draw_o.rectangle([(768, 660), (1024, 768)], fill=(255, 38, 25))    # Headlight
draw_o.rectangle([(512, 768), (768, 1024)], fill=(220, 190, 0))    # Tyre rubber
draw_o.rectangle([(768, 768), (1024, 1024)], fill=(255, 89, 216))  # Rim

orm_path = os.path.join(out_dir, "auto_rickshaw_orm.png")
img_orm.save(orm_path)
print("Saved upgraded ORM map to", orm_path)
