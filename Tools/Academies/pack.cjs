// NODE_PATH 指向安装有 three@0.185.1 和 esbuild@0.25.12 的 node_modules。
const fs = require("node:fs")
const path = require("node:path")
const {gzipSync} = require("node:zlib")
const {buildSync} = require("esbuild")
const root = path.resolve(__dirname, "../..")
const models = path.join(root, "SourceArt/Academies")
const output = path.join(root, "Preview/Academies/双书院.html")
const app = buildSync({
  entryPoints: [path.join(__dirname, "viewer.js")],
  nodePaths: (process.env.NODE_PATH || "").split(path.delimiter).filter(Boolean),
  bundle: true, minify: true, write: false, target: "es2022", legalComments: "inline"
}).outputFiles[0].text
const license = fs.readFileSync(path.join(path.dirname(require.resolve("three")), "../LICENSE"), "utf8")
let page = fs.readFileSync(path.join(__dirname, "viewer.html"), "utf8")
for (const name of ["Boya", "Chengyi", "Context"]) {
  const glb = fs.readFileSync(path.join(models, name+".glb"))
  if (glb.toString("ascii", 0, 4) !== "glTF") throw new Error("GLB 文件格式无效 " + name)
  const payload = gzipSync(glb, {level: 7}).toString("base64")
  page = page.replace("__"+name+"__", () => payload)
}
page = page.replace("__APP__", () => "/* "+license+" */\n"+app.replace(/<\/script/gi, "<\\/script"))
fs.mkdirSync(path.dirname(output), {recursive: true})
fs.writeFileSync(output, page)
// 直接进入首层百叶窗，文件名区别于已经打开的旧页面，内嵌同一套最新模型。
const review = path.join(path.dirname(output),"双书院·首层窗户版.html")
const focused = page.replace('<html lang="zh-CN">','<html lang="zh-CN" data-start="#Boya/north/louver">')
if (focused===page) throw new Error("未找到预览起始标签")
fs.writeFileSync(review, focused)
console.log(output, (Buffer.byteLength(page)/1e6).toFixed(2), "MB")
