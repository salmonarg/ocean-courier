import sys
import fontforge
import psMat
import os

def build(base_path, donor_path, out_path, font_weight):
    print(f"--- Building {font_weight} ---")
    print(f"Opening: {base_path}, {donor_path}")
    base = fontforge.open(base_path)
    donor = fontforge.open(donor_path)

    donor.em = base.em

    print("Unlinking references in donor...")
    for g in donor.glyphs():
        g.unlinkRef()

    western_width = base[0x61].width
    han_width = western_width * 2
    
    print("Calculating Han global bbox...")
    g_ymin = 10000
    g_ymax = -10000
    g_xmin = 10000
    g_xmax = -10000
    
    for code in range(0x4E00, 0x9FFF):
        if code in donor:
            bb = donor[code].boundingBox()
            if bb == (0.0, 0.0, 0.0, 0.0): continue
            g_xmin = min(g_xmin, bb[0])
            g_ymin = min(g_ymin, bb[1])
            g_xmax = max(g_xmax, bb[2])
            g_ymax = max(g_ymax, bb[3])
            
    print(f"Global Han BBox: xmin={g_xmin}, ymin={g_ymin}, " \
          f"xmax={g_xmax}, ymax={g_ymax}")
    
    dy = base.ascent - g_ymax
    dx = (han_width / 2.0) - ((g_xmax + g_xmin) / 2.0)
    transform_matrix = psMat.translate(dx, dy)

    print("Copying missing glyphs from donor to base...")
    donor_codes = [g.unicode for g in donor.glyphs() if g.unicode != -1]
    
    count = 0
    total = len(donor_codes)
    for code in donor_codes:
        if code not in base:
            base.createChar(code)
            donor.selection.select(code)
            donor.copy()
            base.selection.select(code)
            base.paste()
            
            target_glyph = base[code]
            target_glyph.unicode = code
            
            if code >= 0x3400:
                target_glyph.transform(transform_matrix)
                target_glyph.width = han_width
            else:
                target_glyph.width = donor[code].width
        
        count += 1
        if count % 5000 == 0:
            print(f"Processed {count}/{total} glyphs...")

    style_name = font_weight.replace(" ", "")
    base.fontname = f"OceanCourier-{style_name}"
    base.familyname = "Ocean Courier"
    base.fullname = f"Ocean Courier {font_weight}"
    base.weight = font_weight
    
    base.ascent = 800
    base.descent = 200
    base.os2_typoascent = 800
    base.os2_typodescent = -200
    base.os2_winascent = 800
    base.os2_windescent = 200
    base.hhea_ascent = 800
    base.hhea_descent = -200
    
    print(f"Saving {out_path}...")
    base.generate(out_path)
    base.close()
    donor.close()
    print("Done!")

if __name__ == "__main__":

    tasks = [
        ("Xorg-Courier-10-Pitch-BT/c0419bt_.otf",
         "MapleMonoNL-CN-unhinted/MapleMonoNL-CN-Regular.ttf",
         "dist/Ocean-Courier-Regular.ttf", "Regular"),
        ("Xorg-Courier-10-Pitch-BT/c0583bt_.otf",
         "MapleMonoNL-CN-unhinted/MapleMonoNL-CN-Bold.ttf",
         "dist/Ocean-Courier-Bold.ttf", "Bold"),
        ("Xorg-Courier-10-Pitch-BT/c0582bt_.otf",
         "MapleMonoNL-CN-unhinted/MapleMonoNL-CN-Italic.ttf",
         "dist/Ocean-Courier-Italic.ttf", "Italic"),
        ("Xorg-Courier-10-Pitch-BT/c0611bt_.otf",
         "MapleMonoNL-CN-unhinted/MapleMonoNL-CN-BoldItalic.ttf",
         "dist/Ocean-Courier-BoldItalic.ttf", "Bold Italic")
    ]
    
    if not os.path.exists("dist"):
        os.makedirs("dist")
    
    for base, donor, out, weight in tasks:
        if os.path.exists(base) and os.path.exists(donor):
            build(base, donor, out, weight)
        else:
            print(f"Skip: {base} or {donor} not found.")
