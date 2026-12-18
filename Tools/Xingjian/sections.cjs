// 使用本机中文字体把两张矢量底图导出为原尺寸 PNG。
const {chromium}=require("playwright")
const path=require("node:path")
const {pathToFileURL}=require("node:url")
const dir=path.join(__dirname, "../../Preview/Xingjian")
;(async()=>{
  const browser=await chromium.launch({channel:"msedge",headless:true})
  try {
    const page=await browser.newPage({viewport:{width:3000,height:2600},deviceScaleFactor:1})
    for (const id of ["1F","2F","1F-layout","2F-layout"]) {
      const file=path.join(dir,id)
      await page.goto(pathToFileURL(file+".svg").href)
      await page.evaluate(()=>document.fonts.ready)
      await page.locator("svg").waitFor()
      await page.screenshot({path:file+".png"})
    }
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
