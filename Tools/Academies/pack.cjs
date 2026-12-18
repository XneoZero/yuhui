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
// 保留旧入口。复用整栋页面中的模型，原有书签中的视角优先。
const review = path.join(path.dirname(output),"双书院·首层窗户版.html")
fs.writeFileSync(review, `<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<title>双书院 · 首层窗户</title>
<a href="双书院.html#Boya/north/louver">查看博雅书院首层北翼窗户</a>
<script>location.replace("双书院.html" + (location.hash || "#Boya/north/louver"))</script>
</html>
`)
console.log(output, (Buffer.byteLength(page)/1e6).toFixed(2), "MB")
