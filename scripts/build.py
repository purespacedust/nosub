"""Build the static site and select a deterministic daily satire edition."""

import argparse
import json
import shutil
import subprocess
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START = date(2026, 1, 1)
LAUNCH_POSTS = tuple(json.loads(Path(__file__).with_name("posts.json").read_text(encoding="utf-8")))
PRODUCTS = (
    "Doorbell", "Toaster", "Office Chair", "Alarm Clock", "Kitchen Light",
    "Water Bottle", "Elevator", "Thermostat", "Parking Meter",
    "Desk Drawer", "Shower Curtain", "Umbrella", "Reading Lamp",
    "Coffee Mug", "Refrigerator", "Microwave", "Door Handle",
    "Window Blinds", "Laundry Basket",
)
JOKES = (
    ("Basic Plan", "Includes the button. Pressing it requires Plus."),
    ("Free Trial", "Your free trial ends when you read this line."),
    ("Lifetime Plan", "Lifetime refers to the current pricing page."),
    ("Family Plan", "Share with up to zero members of your household."),
    ("Offline Mode", "Connect to the internet to activate offline mode."),
    ("Premium Tier", "Unlock the features removed from the Basic plan."),
    ("Renewal Notice", "We lowered the renewal price by raising the fees."),
    ("Cancellation", "Cancellation is available as a paid add-on."),
    ("Annual Plan", "Pay today to save on paying again tomorrow."),
    ("Early Access", "Get early access to the next price increase."),
    ("Security Update", "Your password now requires a monthly renewal."),
    ("Legacy Plan", "Keep your old rate for one billing conversation."),
    ("Pause Plan", "Pause the service while billing continues."),
    ("Customer Support", "Upgrade to speak with the upgrade department."),
    ("Ownership Tier", "We own it. You get a receipt."),
    ("Bundle Offer", "Pay for four services to keep using one."),
    ("Processing Fee", "There is a fee to display this fee."),
    ("Express Plan", "Priority placement in the cancellation queue."),
    ("Terms Update", "By blinking, you agree to the new terms."),
)
LOGO_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".svg", ".avif", ".gif"}


def edition_for(day):
    offset = (day - START).days
    cycle, joke_index = divmod(offset, len(JOKES))
    product_index = (cycle + joke_index) % len(PRODUCTS)
    label, punchline = JOKES[joke_index]
    return {
        "date": day.isoformat(),
        "headline": f"{PRODUCTS[product_index]} {label}",
        "punchline": punchline,
        "launch_post": LAUNCH_POSTS[offset % len(LAUNCH_POSTS)],
        "image": f"daily/{day.isoformat()}.png",
    }


def render_meme(edition, output):
    converter = shutil.which("magick") or shutil.which("convert")
    if not converter:
        raise SystemExit("Install ImageMagick and DejaVu Sans to render daily memes.")
    subprocess.run([
        converter, "-size", "1200x630", "xc:#101010",
        "-fill", "#ff414b", "-draw", "rectangle 0,0 1199,19",
        "-stroke", "#777777", "-strokewidth", "2", "-draw", "line 74,435 1126,435",
        "+stroke", "-font", "DejaVu-Sans-Bold", "-pointsize", "29",
        "-fill", "#ff414b", "-annotate", "+74+115", "UNSUBSCRIBE / DAILY SATIRE",
        "-fill", "white", "-pointsize", "60", "-annotate", "+74+250", edition["headline"],
        "-font", "DejaVu-Sans", "-pointsize", "31", "-annotate", "+74+341", edition["punchline"],
        "-font", "DejaVu-Sans-Bold", "-fill", "#ff414b", "-pointsize", "48",
        "-annotate", "+74+519", "Cancel everything.",
        "-font", "DejaVu-Sans", "-fill", "white", "-pointsize", "26",
        "-annotate", "+74+575", f'$NOSUB / {edition["date"]} UTC',
        "-strip", f"PNG24:{output}",
    ], check=True)


def build(day):
    output = ROOT / "dist"
    if output.exists():
        shutil.rmtree(output)
    shutil.copytree(ROOT / "site", output)
    daily = output / "daily"
    daily.mkdir()
    edition = edition_for(day)
    logos = sorted(path for path in (output / "assets").glob("logo.*")
                   if path.is_file() and path.suffix.lower() in LOGO_EXTENSIONS)
    if len(logos) > 1:
        raise SystemExit("Keep exactly one original logo in site/assets/logo.*")
    if logos:
        edition["logo"] = f"assets/{logos[0].name}"
    render_meme(edition, output / edition["image"])
    (daily / "edition.json").write_text(json.dumps(edition, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", type=date.fromisoformat,
                        default=datetime.now(timezone.utc).date())
    build(parser.parse_args().date)
