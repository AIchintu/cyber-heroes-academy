#!/usr/bin/env python3
"""Generate a six-slide Instagram carousel for the Cyber Heroes Academy course."""
from html import escape
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "posts" / "cyber-career-roadmap"

NAVY = "#07102B"
PANEL = "#111D45"
YELLOW = "#FFD21F"
BLUE = "#4DA3FF"
WHITE = "#F7F9FF"
MUTED = "#B9C8EA"
GREEN = "#25D366"


def text(lines, x, y, size, color=WHITE, weight=700, line_height=None):
    line_height = line_height or int(size * 1.15)
    return "".join(
        f'<text x="{x}" y="{y + i * line_height}" font-family="Arial, sans-serif" '
        f'font-size="{size}" font-weight="{weight}" fill="{color}">{escape(line)}</text>'
        for i, line in enumerate(lines)
    )


def card(x, y, number, title, body, width=920, accent=BLUE):
    return f'''
<rect x="{x}" y="{y}" width="{width}" height="164" rx="24" fill="{PANEL}" stroke="#26396F" stroke-width="2"/>
<rect x="{x + 24}" y="{y + 28}" width="56" height="56" rx="18" fill="{accent}"/>
{text([number], x + 40, y + 67, 25, NAVY, 900)}
{text([title], x + 108, y + 58, 31, WHITE, 800)}
{text(body, x + 108, y + 104, 24, MUTED, 500, 32)}
'''


def base(index, eyebrow, content):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0D1D50"/><stop offset="1" stop-color="{NAVY}"/></linearGradient>
  <pattern id="grid" width="52" height="52" patternUnits="userSpaceOnUse"><path d="M52 0H0V52" fill="none" stroke="#91B4FF" stroke-opacity=".08" stroke-width="1"/></pattern>
  <radialGradient id="glow"><stop stop-color="#2356B8" stop-opacity=".58"/><stop offset="1" stop-color="#2356B8" stop-opacity="0"/></radialGradient>
</defs>
<rect width="1080" height="1350" fill="url(#bg)"/>
<rect width="1080" height="1350" fill="url(#grid)"/>
<circle cx="1020" cy="210" r="330" fill="url(#glow)"/>
<rect width="1080" height="14" fill="{YELLOW}"/>
<path d="M68 76l25-10 25 10v22c0 19-12 33-25 39-13-6-25-20-25-39z" fill="{YELLOW}"/>
<path d="M82 97l8 8 15-18" fill="none" stroke="{NAVY}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
{text(["CYBER HEROES ACADEMY"], 138, 98, 25, WHITE, 800)}
<rect x="738" y="58" width="274" height="48" rx="24" fill="#162858" stroke="#405B9A"/>
{text([eyebrow.upper()], 763, 89, 17, MUTED, 700)}
{content}
<path d="M68 1252H1012" stroke="#344A83" stroke-width="2"/>
{text(["45-DAY CYBERSECURITY ROADMAP"], 68, 1296, 18, MUTED, 700)}
{text([f"{index:02d} / 06"], 914, 1296, 20, YELLOW, 800)}
<rect x="68" y="1318" width="944" height="6" rx="3" fill="#20315F"/>
<rect x="68" y="1318" width="{int(944 * index / 6)}" height="6" rx="3" fill="{YELLOW}"/>
</svg>'''


def render_jpeg(svg_path):
    jpg_path = svg_path.with_suffix(".jpg")
    try:
        import cairosvg
        from PIL import Image
    except ImportError:
        chrome = shutil.which("google-chrome") or shutil.which("chromium")
        if not chrome:
            raise RuntimeError("Rendering needs CairoSVG and Pillow, or Google Chrome.")
        subprocess.run(
            [
                chrome,
                "--headless",
                "--no-sandbox",
                "--disable-gpu",
                "--hide-scrollbars",
                "--window-size=1080,1350",
                f"--screenshot={jpg_path}",
                svg_path.resolve().as_uri(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return jpg_path

    png_path = svg_path.with_suffix(".tmp.png")
    cairosvg.svg2png(
        url=str(svg_path), write_to=str(png_path), output_width=1080, output_height=1350
    )
    try:
        Image.open(png_path).convert("RGB").save(jpg_path, "JPEG", quality=92)
    finally:
        png_path.unlink(missing_ok=True)
    return jpg_path


def create_slides():
    OUT.mkdir(parents=True, exist_ok=True)
    slides = []

    hero = f'''
{text(["Want a future", "in cybersecurity?"], 68, 300, 82, WHITE, 900, 94)}
<rect x="68" y="520" width="12" height="106" rx="6" fill="{YELLOW}"/>
{text(["Start with a roadmap —", "not a random list of tools."], 108, 562, 36, MUTED, 600, 48)}
<rect x="68" y="696" width="944" height="286" rx="32" fill="#12275D" stroke="#3B67B6" stroke-width="2"/>
<circle cx="250" cy="836" r="102" fill="{YELLOW}"/>
{text(["45"], 194, 850, 90, NAVY, 900)}
{text(["DAYS"], 214, 892, 24, NAVY, 900)}
{text(["Build real foundations.", "Practice in guided labs.", "Learn step by step."], 416, 800, 34, WHITE, 750, 54)}
<rect x="68" y="1030" width="944" height="94" rx="24" fill="{YELLOW}"/>
{text(["STUDENTS  •  FRESHERS  •  IT PROS  •  CAREER SWITCHERS"], 105, 1088, 24, NAVY, 850)}
{text(["Live online  |  Telugu + English  |  Beginners welcome"], 68, 1188, 24, WHITE, 650)}
'''
    slides.append(base(1, "START HERE", hero))

    foundations = f'''
{text(["Build strong", "foundations first."], 68, 286, 78, WHITE, 900, 90)}
{text(["A clear learning path beats tool collecting."], 68, 470, 29, MUTED, 600)}
{card(68, 548, "01", "Understand networks", ["Learn how devices and services communicate.", "Security starts with knowing what you are protecting."])}
{card(68, 742, "02", "Get comfortable with Linux", ["Practice core commands and system basics.", "Build confidence from the command line."], accent=YELLOW)}
{card(68, 936, "03", "Learn security fundamentals", ["Move from basics into web and network security.", "Beginners are welcome; topics build step by step."], accent=GREEN)}
'''
    slides.append(base(2, "THE FOUNDATION", foundations))

    practice = f'''
{text(["Practice safely.", "Learn the method."], 68, 286, 78, WHITE, 900, 90)}
{text(["Ethical security means permission first."], 68, 470, 29, MUTED, 600)}
{card(68, 548, "01", "Understand common web risks", ["Explore the OWASP Top 10 in a learning context.", "Focus on why issues happen and how to fix them."], accent=YELLOW)}
{card(68, 742, "02", "Use the tester's workflow", ["Learn Burp Suite and ZAP for web app testing.", "Verify findings; separate real issues from noise."], accent=BLUE)}
{card(68, 936, "03", "Build practical confidence", ["Practice in approved labs and test environments.", "Only test real systems when you have permission."], accent=GREEN)}
'''
    slides.append(base(3, "ETHICAL PRACTICE", practice))

    modern = f'''
{text(["Build beyond", "one tool."], 68, 286, 78, WHITE, 900, 90)}
{text(["A broader skill set for modern security work."], 68, 470, 29, MUTED, 600)}
<rect x="68" y="548" width="450" height="240" rx="26" fill="{PANEL}" stroke="#26396F" stroke-width="2"/>
<rect x="562" y="548" width="450" height="240" rx="26" fill="{PANEL}" stroke="#26396F" stroke-width="2"/>
<rect x="68" y="824" width="450" height="240" rx="26" fill="{PANEL}" stroke="#26396F" stroke-width="2"/>
<rect x="562" y="824" width="450" height="240" rx="26" fill="{PANEL}" stroke="#26396F" stroke-width="2"/>
{text(["01  NETWORKS"], 100, 603, 22, BLUE, 850)}
{text(["Nmap • Nessus", "Metasploit"], 100, 662, 31, WHITE, 750, 42)}
{text(["02  CODE"], 594, 603, 22, YELLOW, 850)}
{text(["Code review", "Secrets • CVEs"], 594, 662, 31, WHITE, 750, 42)}
{text(["03  DEVSECOPS"], 100, 879, 22, GREEN, 850)}
{text(["Security in the", "delivery pipeline"], 100, 938, 31, WHITE, 750, 42)}
{text(["04  AI + AUTOMATION"], 594, 879, 22, BLUE, 850)}
{text(["n8n • AI agents", "MCP • cloud basics"], 594, 938, 31, WHITE, 750, 42)}
{text(["Tools are part of the plan—not the whole plan."], 68, 1146, 27, MUTED, 650)}
'''
    slides.append(base(4, "THE SKILL STACK", modern))

    support = f'''
{text(["A guided path,", "not solo learning."], 68, 286, 78, WHITE, 900, 90)}
{text(["Training designed for steady practice and support."], 68, 470, 28, MUTED, 600)}
{card(68, 548, "01", "Live, online classes", ["Google Meet sessions, taught in Telugu + English.", "Learn with a working cyber security professional."], accent=BLUE)}
{card(68, 742, "02", "Resources to revise", ["Recordings, daily slides, reference notes and labs.", "Review topics again as you build your skills."], accent=YELLOW)}
{card(68, 936, "03", "Career support", ["Resume and interview guidance, plus certificate.", "Trainer brings 6+ years of security experience."], accent=GREEN)}
'''
    slides.append(base(5, "WHAT YOU GET", support))

    cta = f'''
{text(["Take the first", "step today."], 68, 286, 82, WHITE, 900, 94)}
{text(["Ask questions. Check the fit. Then decide."], 68, 486, 31, MUTED, 600)}
<rect x="68" y="566" width="944" height="380" rx="34" fill="#112859" stroke="#3B67B6" stroke-width="2"/>
<circle cx="540" cy="666" r="45" fill="{GREEN}"/>
<path d="M520 658q20 25 40 0M528 645q12 18 24 0" fill="none" stroke="{NAVY}" stroke-width="7" stroke-linecap="round"/>
{text(["WHATSAPP US"], 104, 772, 25, MUTED, 800)}
{text(["+91 70367 68673"], 104, 850, 68, WHITE, 900)}
{text(["Ask for upcoming demo, batch dates & fee."], 104, 908, 27, YELLOW, 750)}
<rect x="68" y="1000" width="944" height="104" rx="24" fill="{YELLOW}"/>
{text(["45 DAYS  •  LIVE ONLINE  •  TELUGU + ENGLISH"], 104, 1064, 28, NAVY, 850)}
{text(["No job guarantee—just structured learning, guided practice and career support."], 68, 1172, 22, MUTED, 550)}
'''
    slides.append(base(6, "YOUR NEXT STEP", cta))

    for index, svg in enumerate(slides, start=1):
        svg_path = OUT / f"slide-{index:02d}.svg"
        svg_path.write_text(svg, encoding="utf-8")
        render_jpeg(svg_path)

    caption = """Planning a move into cybersecurity? Don't start by collecting tools. Build the foundations first, then practice ethically in guided labs and learn web, network, code, DevSecOps and AI security basics.

Cyber Heroes Academy offers 45-day live online training in Telugu + English. The course includes beginner-friendly lessons, practical labs, recordings, daily study material, resume and interview support, and a completion certificate. Training does not guarantee a job; outcomes depend on your practice and effort.

Students, freshers, IT professionals and career switchers: WhatsApp +91 70367 68673 to ask about the next demo, current batch dates and fee. Save this roadmap and share it with someone exploring cybersecurity.

#CyberSecurityTraining #EthicalHacking #CareerSwitch #Freshers #TeluguTech"""
    (OUT / "caption.txt").write_text(caption + "\n", encoding="utf-8")
    print(f"Wrote {len(slides)} carousel slides and caption to {OUT}")


if __name__ == "__main__":
    create_slides()
