"""Builds the web installer data from the release folders already copied into site/firmware/<version>/.

For every version folder: checks every file against its SHA256SUMS.txt, writes one ESP Web Tools manifest per
board (<board>.json, the full image at 0x0) and finally site/versions.json (newest first).
Usage: python gen_site.py <site dir>  (run by .github/workflows/pages.yml)
"""
import hashlib, json, os, re, sys

BOARDS = {  # env -> (chip family for ESP Web Tools, short name)
    "esp32-sh1106": ("ESP32", "ESP32 DevKit + OLED SH1106 1.3\""),
    "esp32-ssd1306": ("ESP32", "ESP32 DevKit + OLED SSD1306 0.96\""),
    "esp32-nodisp": ("ESP32", "ESP32 DevKit, no display"),
    "esp32-NOOTA": ("ESP32", "ESP32 DevKit, single slot (NOOTA)"),
    "esp32c3-sh1106": ("ESP32-C3", "ESP32-C3 + OLED SH1106"),
    "esp32c3-ssd1306": ("ESP32-C3", "ESP32-C3 + OLED SSD1306"),
    "esp32c3-nodisp": ("ESP32-C3", "ESP32-C3, no display"),
    "esp32c3-NOOTA": ("ESP32-C3", "ESP32-C3, single slot (NOOTA)"),
    "esp32s3-sh1106": ("ESP32-S3", "ESP32-S3 DevKitC + OLED SH1106"),
    "esp32s3-N16R8": ("ESP32-S3", "ESP32-S3 N16R8 (16 MB / 8 MB PSRAM)"),
    "esp32s3-NOOTA": ("ESP32-S3", "ESP32-S3, single slot (NOOTA)"),
    "TTGO-TWR": ("ESP32-S3", "LilyGO T-TWR"),
    "esp32c6": ("ESP32-C6", "ESP32-C6"),
}


def vkey(v):
    return [int(x) if x.isdigit() else x for x in re.findall(r"\d+|[a-z]+", v.lower())]


def main(site):
    fw = os.path.join(site, "firmware")
    versions = []
    for ver in sorted(os.listdir(fw), key=vkey, reverse=True):
        d = os.path.join(fw, ver)
        if not os.path.exists(os.path.join(d, "SHA256SUMS.txt")):
            print(ver, "skipped: no SHA256SUMS.txt")
            continue
        sums = {}
        for line in open(os.path.join(d, "SHA256SUMS.txt"), encoding="utf-8"):
            h, name = line.split()
            sums[name.lstrip("*")] = h
        boards = []
        for env, (chip, label) in BOARDS.items():
            full, upd = f"{env}-full.bin", f"{env}-update.bin"
            if not os.path.exists(os.path.join(d, full)):
                continue
            for f in (full, upd):
                got = hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest()
                if got != sums.get(f):
                    sys.exit(f"{ver}/{f}: SHA256 does not match SHA256SUMS.txt")
            manifest = {
                "name": "ESP32APRS-Plus",
                "version": ver,
                "new_install_prompt_erase": True,  # the installer asks: erase (clean start) or keep settings
                "new_install_improv_wait_time": 0,  # the firmware does not speak Improv
                "builds": [{"chipFamily": chip, "parts": [{"path": full, "offset": 0}]}],
            }
            json.dump(manifest, open(os.path.join(d, f"{env}.json"), "w", encoding="utf-8"), indent=1)
            boards.append({"env": env, "chip": chip, "label": label, "full": full, "update": upd,
                           "sha256": sums[full], "size": os.path.getsize(os.path.join(d, full))})
        print(ver, len(boards), "boards")
        if boards:
            versions.append({"version": ver, "boards": boards})
    if not versions:
        sys.exit("no version with installer files")
    json.dump({"latest": versions[0]["version"], "versions": versions},
              open(os.path.join(site, "versions.json"), "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
