"""Get the fonts of the books and make the fixed styles that the press needs, in the folder build/fonts/. All fonts have the SIL Open Font License.

usage: python3 scripts/fonts.py [FOLDER]
"""

import concurrent.futures
import hashlib
import pathlib
import sys
import urllib.request

GOOGLE = "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/"
WENKAI = "https://github.com/lxgw/LxgwWenkaiGB/releases/download/v1.530/"
SOURCES = {
    "Commissioner.ttf": (GOOGLE + "commissioner/Commissioner%5BFLAR,VOLM,slnt,wght%5D.ttf", "866b403dd8ab4168858e1e8fca6485eea5c3ea7b99f7342039d083f28d561912"),
    "Literata.ttf": (GOOGLE + "literata/Literata%5Bopsz,wght%5D.ttf", "b41138c9373112f32abb589cc22e8674b06ed4048b0c513be922bdd26f274440"),
    "Literata-Italic.ttf": (GOOGLE + "literata/Literata-Italic%5Bopsz,wght%5D.ttf", "d483dfaeba9cbf4ce71d32a52ee65df82f7e35b15fff8d1011cdb242d1fcd465"),
    "KleeOne-Regular.ttf": (GOOGLE + "kleeone/KleeOne-Regular.ttf", "bf4063f030cc2ae6adf0a11424a1888e5c0eb4438f1f6d02f52294af868e9b3a"),
    "KleeOne-SemiBold.ttf": (GOOGLE + "kleeone/KleeOne-SemiBold.ttf", "b031ec426c23ca1143ef1f7d58bee7a79efe119ed654152f121c922202b303fd"),
    "LXGWWenKaiGB-Regular.ttf": (WENKAI + "LXGWWenKaiGB-Regular.ttf", "5561d48097d92e5ab99fe7b1459d381bbcdff533bfc479207b089c6860c3990e"),
    "LXGWWenKaiGB-Medium.ttf": (WENKAI + "LXGWWenKaiGB-Medium.ttf", "6d30174e433f33c582f6dc2e221aea0d53ca70f2f6ee12929bb60577bb24cc73"),
}
AXES = ("STAT", "fvar", "avar")


def fetch(name, folder):
    url, sha = SOURCES[name]
    path = folder / name
    if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        with urllib.request.urlopen(url, timeout=120) as r:
            data = r.read()
        found = hashlib.sha256(data).hexdigest()
        if found != sha:
            sys.exit(f"fonts: {name} has the sha256 {found} and not {sha}")
        path.write_bytes(data)
    return path


def fixed(source, out, family, style, weight, italic=False, **axes):
    """One fixed style of a variable font, with its own family name, because Typst does not read the axes."""
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    font = instancer.instantiateVariableFont(TTFont(source, recalcTimestamp=False), {"wght": weight, **axes})
    names = font["name"]
    for r in list(names.names):
        if r.nameID in (1, 2, 3, 4, 6, 16, 17, 21, 22, 25):
            names.removeNames(nameID=r.nameID)
    full = family if style == "Regular" else f"{family} {style}"
    for i, v in {1: full, 2: "Italic" if italic else "Regular", 3: f"{full} l3", 4: f"{family} {style}", 6: f"{family}-{style}".replace(" ", ""), 16: family, 17: style}.items():
        names.setName(v, i, 3, 1, 0x409)
    os2 = font["OS/2"]
    os2.usWeightClass = weight
    os2.fsSelection = os2.fsSelection & ~0b1100001 | italic | (weight == 700) << 5 | (weight == 400 and not italic) << 6
    font["head"].macStyle = (weight == 700) | italic << 1
    for table in AXES:
        if table in font:
            del font[table]
    font.save(out)


def main(folder):
    done, script = folder / "done", hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
    if done.exists() and done.read_text() == script:
        return
    source = folder / "source"
    source.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor() as pool:
        paths = dict(zip(SOURCES, pool.map(fetch, SOURCES, [source] * len(SOURCES))))
    for name, path in paths.items():
        if name.startswith(("KleeOne", "LXGW")):
            (folder / name).write_bytes(path.read_bytes())
    with concurrent.futures.ProcessPoolExecutor(3) as pool:
        jobs = []
        for weight, style in ((400, "Regular"), (700, "Bold")):
            jobs.append(pool.submit(fixed, paths["Literata.ttf"], folder / f"Literata-{style}.ttf", "Literata", style, weight, opsz=11))
            jobs.append(pool.submit(fixed, paths["Literata-Italic.ttf"], folder / f"Literata-{style}Italic.ttf", "Literata", f"{style} Italic".replace("Regular ", ""), weight, True, opsz=11))
        for weight, style in ((400, "Regular"), (500, "Medium"), (600, "SemiBold"), (700, "Bold")):
            jobs.append(pool.submit(fixed, paths["Commissioner.ttf"], folder / f"Commissioner-{style}.ttf", "Commissioner", style, weight, FLAR=0, VOLM=0, slnt=0))
        for weight, style in ((700, "Bold"), (800, "ExtraBold")):
            jobs.append(pool.submit(fixed, paths["Commissioner.ttf"], folder / f"CommissionerDisplay-{style}.ttf", "Commissioner Display", style, weight, FLAR=100, VOLM=0, slnt=0))
        for job in jobs:
            job.result()
    for path in sorted(folder.glob("*.ttf")):
        print(path)
    done.write_text(script)


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "build/fonts"))
