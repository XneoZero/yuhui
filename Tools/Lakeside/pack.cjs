// 离线查看页只内嵌模型、查看器和可选的渲染图，不依赖网络或本地服务器。
const fs = require("node:fs")
const path = require("node:path")
const {gzipSync} = require("node:zlib")
const {buildSync} = require("esbuild")
const root = path.resolve(__dirname, "../..")
const preview = path.join(root, "Preview/Lakeside")
const glb = fs.readFileSync(path.join(root, "SourceArt/Lakeside/Lakeside.glb"))
if (glb.toString("ascii", 0, 4) !== "glTF" || glb.readUInt32LE(8) !== glb.length)
  throw new Error("请先导出完整的 Lakeside.glb")
const bundled = buildSync({
  entryPoints: [path.join(__dirname, "viewer.js")],
  nodePaths: (process.env.NODE_PATH || "").split(path.delimiter).filter(Boolean),
  format: "iife", bundle: true, minify: true, write: false, target: "es2022", legalComments: "inline"
})
const license = fs.readFileSync(path.join(path.dirname(require.resolve("three")), "../LICENSE"), "utf8")
const js = "/* " + license + " */\n" + bundled.outputFiles[0].text
const hero = path.join(preview, "hero.jpg")
const page = fs.readFileSync(path.join(__dirname, "viewer.html"), "utf8")
  .replace("__APP__", () => js.replace(/<\/script/gi, "<\\/script"))
  .replace("__HERO__", () => fs.existsSync(hero) ? "data:image/jpeg;base64,"+fs.readFileSync(hero).toString("base64") : "")
  .replace("__GLB__", () => gzipSync(glb, {level:9}).toString("base64"))
fs.mkdirSync(preview, {recursive:true})
const target = path.join(preview, "双苑与育心湖.html")
fs.writeFileSync(target, page)
console.log(target, (Buffer.byteLength(page)/1e6).toFixed(2), "MB")
