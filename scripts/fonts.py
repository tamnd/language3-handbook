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
    "SourceSans3.ttf": (GOOGLE + "sourcesans3/SourceSans3%5Bwght%5D.ttf", "042fe2cc0b933e328410d7acbd0aa6a1873dca5aef81875f4bc214b08825c7b9"),
    "SourceSans3-Italic.ttf": (GOOGLE + "sourcesans3/SourceSans3-Italic%5Bwght%5D.ttf", "39e3ab05ccd7cb94907c31005bb5bec1d5432f0b096a2b782976e217a540eb6c"),
    "Baloo2.ttf": (GOOGLE + "baloo2/Baloo2%5Bwght%5D.ttf", "d47a6852548059b1db49a1319d06d499d546c3fa2237cf9eee9c43c8abb025c2"),
    "PlaypenSans.ttf": (GOOGLE + "playpensans/PlaypenSans%5Bwght%5D.ttf", "e083f9da8be210e08ea982ab510894641aab37590e70620d6db73f8de881ec4a"),
    "NotoSansKR.ttf": (GOOGLE + "notosanskr/NotoSansKR%5Bwght%5D.ttf", "194018e6b2b293a7964f037b25c0249ce1418bc9ab3c971060a03aa57861e252"),
    "PoorStory-Regular.ttf": (GOOGLE + "poorstory/PoorStory-Regular.ttf", "831ab87f7b5463f9cd83ac249bf386816f3a478f1d226427c88cac907adb7ee2"),
    "NotoSansDevanagari.ttf": (GOOGLE + "notosansdevanagari/NotoSansDevanagari%5Bwdth,wght%5D.ttf", "14ec4af41f27482216d1c2229f417ff9b1425e1babb014e57d1d40d03229853e"),
    "PlaypenSansDeva.ttf": (GOOGLE + "playpensansdeva/PlaypenSansDeva%5Bwght%5D.ttf", "741156a0ea70b12b150625cd715c34f0a921db5f7dd2bceb37043e59764ae3ea"),
    "NotoSansKhmer.ttf": (GOOGLE + "notosanskhmer/NotoSansKhmer%5Bwdth,wght%5D.ttf", "f37a8431a0c5d5ed2f81a767417546aca576a81fb7eff9c924d46aecf828f2ca"),
    "Fasthand-Regular.ttf": (GOOGLE + "fasthand/Fasthand-Regular.ttf", "f4a151d4d01ab2daf53e67904efd2b943c17ac7b7351de4e6ee7bda7697b0a13"),
    "KleeOne-Regular.ttf": (GOOGLE + "kleeone/KleeOne-Regular.ttf", "bf4063f030cc2ae6adf0a11424a1888e5c0eb4438f1f6d02f52294af868e9b3a"),
    "KleeOne-SemiBold.ttf": (GOOGLE + "kleeone/KleeOne-SemiBold.ttf", "b031ec426c23ca1143ef1f7d58bee7a79efe119ed654152f121c922202b303fd"),
    "LongCang-Regular.ttf": (GOOGLE + "longcang/LongCang-Regular.ttf", "e5bf2c3f24ef2327c6f136d8f73e2f9dfdf44896fdbeb35a9515f44777bb91bc"),
    "ZenKurenaido-Regular.ttf": (GOOGLE + "zenkurenaido/ZenKurenaido-Regular.ttf", "58b8d930d9fc10c8a5810c085bae378dacb98d0779073ee6d53d919f19ee6a4f"),
    "LXGWWenKaiGB-Regular.ttf": (WENKAI + "LXGWWenKaiGB-Regular.ttf", "5561d48097d92e5ab99fe7b1459d381bbcdff533bfc479207b089c6860c3990e"),
    "LXGWWenKaiGB-Medium.ttf": (WENKAI + "LXGWWenKaiGB-Medium.ttf", "6d30174e433f33c582f6dc2e221aea0d53ca70f2f6ee12929bb60577bb24cc73"),
}
STYLES = (
    ("Source Sans 3", "SourceSans3", ((400, "Regular"), (500, "Medium"), (600, "SemiBold"), (700, "Bold"), (400, "Italic"), (700, "Bold Italic"))),
    ("Baloo 2", "Baloo2", ((800, "ExtraBold"),)),
    ("Playpen Sans", "PlaypenSans", ((400, "Regular"), (500, "Medium"), (700, "Bold"))),
    ("Noto Sans KR", "NotoSansKR", ((400, "Regular"), (700, "Bold"), (800, "ExtraBold"))),
    ("Noto Sans Devanagari", "NotoSansDevanagari", ((400, "Regular"), (700, "Bold"))),
    ("Playpen Sans Deva", "PlaypenSansDeva", ((400, "Regular"), (500, "Medium"), (700, "Bold"))),
    ("Noto Sans Khmer", "NotoSansKhmer", ((400, "Regular"), (700, "Bold"), (800, "ExtraBold"))),
)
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


def fixed(source, out, family, style, weight, italic=False):
    """One fixed style of a variable font, with its own family name, because Typst does not read the axes."""
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    font = TTFont(source, recalcTimestamp=False)
    font = instancer.instantiateVariableFont(font, {"wght": weight} | {a.axisTag: 100 for a in font["fvar"].axes if a.axisTag == "wdth"})      # 100 is the normal width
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
        if name.startswith(("KleeOne", "LXGW", "PoorStory", "Fasthand", "LongCang", "ZenKurenaido")):
            (folder / name).write_bytes(path.read_bytes())
    with concurrent.futures.ProcessPoolExecutor(3) as pool:
        jobs = []
        for family, name, styles in STYLES:
            for weight, style in styles:
                italic = "Italic" in style
                source = paths[f"{name}-Italic.ttf" if italic else f"{name}.ttf"]
                jobs.append(pool.submit(fixed, source, folder / f"{name}-{style.replace(' ', '')}.ttf", family, style, weight, italic))
        for job in jobs:
            job.result()
    for path in sorted(folder.glob("*.ttf")):
        print(path)
    done.write_text(script)


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "build/fonts"))
