"""在项目根目录执行 python Tools/Academies/markplan.py，打包自包含的首层改图页。"""
from base64 import b64encode
from pathlib import Path


def pack():
    script = Path(__file__).resolve()
    folder = script.parents[2] / "Preview" / "Academies" / "FirstFloor"
    page = script.with_suffix(".html").read_text(encoding="utf-8")
    for name in ("Boya", "Chengyi"):
        data = (folder / (name + ".svg")).read_bytes()
        page = page.replace("__" + name + "__", b64encode(data).decode("ascii"))
    output = folder / "首层改图.html"
    output.write_text(page, encoding="utf-8")
    print(output)


if __name__ == "__main__":
    pack()
