// node Tools/Xingjian/annotate.cjs
// 底图、绘图工具与导出逻辑都保存在单个 HTML 文件中。
const fs = require("node:fs")
const path = require("node:path")
const directory = path.resolve(__dirname, "../../Preview/Xingjian")
const showLayout = process.argv.includes('--layout')
let html = fs.readFileSync(path.join(__dirname, "annotate.html"), "utf8")
for (const plan of ["1F", "2F"]) {
  const png = fs.readFileSync(path.join(directory, plan + (showLayout ? "-layout.png" : ".png")))
  if (png.toString("ascii", 1, 4) !== "PNG" ||
      png.readUInt32BE(16) !== 3000 || png.readUInt32BE(20) !== 2600)
    throw Error(plan + ".png 应为 3000 × 2600 像素的 PNG 底图")
  html = html.replace("__" + plan + "__", () => png.toString("base64"))
}
const output = path.join(directory, showLayout ? "分层校对.html" : "内部标注.html")
fs.writeFileSync(output, html)
console.log(output, (Buffer.byteLength(html)/1e6).toFixed(2), "MB")
