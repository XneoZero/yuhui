"""Make a portable ZIP from a Unity Windows build directory or macOS .app.

    python Tools/Release/package.py Builds/Windows Builds/yuhui-Windows-x64.zip
    python Tools/Release/package.py Builds/macOS/yuhui.app Builds/yuhui-macOS.zip
"""
import argparse
from pathlib import Path
import plistlib
import shutil
import stat
import tempfile
import zipfile


# Both byte orders of thin and universal Mach-O headers, 32 and 64 bit.
MAGIC = (0xFEEDFACE, 0xFEEDFACF, 0xCAFEBABE, 0xCAFEBABF)
MACH_O = {word.to_bytes(4, order) for word in MAGIC for order in ("big", "little")}
EXCLUDE = ("_backupthisfolder_butdontshipitwithyourgame",
           "_burstdebuginformation_donotship", ".dsym", ".pdb", ".mdb",
           ".provenance.json", ".ds_store", "thumbs.db")


def validate(source):
    if source.suffix.lower() == ".app":
        contents = source / "Contents"
        with (contents / "Info.plist").open("rb") as file:
            executable = plistlib.load(file)["CFBundleExecutable"]
        with (contents / "MacOS" / executable).open("rb") as file:
            if file.read(4) not in MACH_O:
                raise ValueError(f"Invalid Mach-O executable: {executable}")
        return source.name
    if not any(p.suffix.lower() == ".exe" and (source / (p.stem + "_Data")).is_dir()
               for p in source.iterdir()) or not (source / "UnityPlayer.dll").is_file():
        raise ValueError("Expected a Windows Unity player directory or a macOS .app")
    return "yuhui"


def add(archive, root, path, name):
    # Windows cannot provide POSIX permissions for the macOS player and helpers.
    if path.is_symlink():
        target = path.readlink()
        if target.anchor or not path.resolve(strict=True).is_relative_to(root):
            raise ValueError(f"Link must be relative and stay inside the build: {path}")
        info = zipfile.ZipInfo(name)
        info.create_system = 3
        info.external_attr = (stat.S_IFLNK | 0o777) << 16
        archive.writestr(info, target.as_posix())
        return
    if getattr(path.lstat(), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Unexpected reparse point: {path}")

    info = zipfile.ZipInfo.from_file(path, name, strict_timestamps=False)
    info.create_system = 3  # Unix
    if info.is_dir():
        info.external_attr = ((stat.S_IFDIR | 0o755) << 16) | 0x10
        archive.writestr(info, b"")
        for child in sorted(path.iterdir()):
            if not child.name.lower().endswith(EXCLUDE):
                add(archive, root, child, f"{name}/{child.name}")
    else:
        with path.open("rb") as file:
            executable = file.read(4) in MACH_O or path.suffix.lower() == ".exe"
            file.seek(0)
            info.external_attr = (stat.S_IFREG | (0o755 if executable else 0o644)) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            with archive.open(info, "w") as dest:
                shutil.copyfileobj(file, dest, length=1024 * 1024)


def package(source, output):
    source = source.resolve(strict=True)
    if output.suffix.lower() != ".zip" or output.resolve().is_relative_to(source):
        raise ValueError("Choose a .zip path outside the build directory")
    name = validate(source)
    output.parent.mkdir(parents=True, exist_ok=True)
    # Replace any previous archive only after a successful build and CRC check.
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        pending = Path(temp) / output.name
        with zipfile.ZipFile(pending, "w") as archive:
            add(archive, source, source, name)
        with zipfile.ZipFile(pending) as archive:
            bad = archive.testzip()
            if bad:
                raise zipfile.BadZipFile(f"CRC check failed: {bad}")
        pending.replace(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path, help="Windows build directory or macOS .app")
    parser.add_argument("output", type=Path, help="ZIP file to create or replace")
    args = parser.parse_args()
    package(args.source, args.output)
    print(args.output)
