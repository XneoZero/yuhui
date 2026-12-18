"""从本地录屏选取三个实景帧，仅导出画面。"""
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[2]
source = root/"information/vdios/非特定场景/e5bcdb89c041d4e10baaad9da0432e36.mp4"
dest = root/"Preview/Hongyi"
dest.mkdir(parents=True,exist_ok=True)
# 仅截取建筑所在区域。秒数是 seek 位置，实际落帧以源视频时间戳为准。
for name,time,region in (("south","0.870","672:420:282:80"),
                         ("se","9.865","544:340:344:100"),
                         ("lobby","12.160","944:590:168:0")):
    subprocess.run(["ffmpeg","-v","error","-y","-ss",time,"-i",str(source),
                    "-an","-frames:v","1","-vf","crop="+region,"-q:v","1",
                    str(dest/f"ref_{name}.jpg")],check=True)
