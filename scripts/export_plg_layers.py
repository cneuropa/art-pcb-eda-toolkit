import asyncio, sys, os, json, base64, glob
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 技能根目录
_html = glob.glob(os.path.join(ROOT, "tools", "PCB_lightgraph*.html"))
if not _html:
    sys.exit("找不到便携版工具：请把 PCB_lightgraph_便携版.html 放到技能根目录 tools/ 下")
HTML = _html[0]
IMG = sys.argv[1]
OUTDIR = sys.argv[2]
T1 = int(sys.argv[3]) if len(sys.argv)>3 else 55   # silkThreshold
T2 = int(sys.argv[4]) if len(sys.argv)>4 else 110  # maskThreshold
if T2 <= T1:
    sys.exit("错误：maskThreshold(t2) 必须大于 silkThreshold(t1)，否则开窗层为 0")
os.makedirs(OUTDIR, exist_ok=True)

def chromium_executable():
    """优先用显式指定，其次用旧 Linux 路径，最后回退 Playwright 自带浏览器。"""
    explicit = os.environ.get("PLAYWRIGHT_CHROMIUM_PATH")
    if explicit and os.path.isfile(explicit):
        return explicit
    if os.path.isfile("/usr/bin/chromium"):
        return "/usr/bin/chromium"
    return None


async def main():
    async with async_playwright() as p:
        browser=await p.chromium.launch(headless=True, executable_path=chromium_executable(),
            args=["--no-sandbox","--disable-gpu","--allow-file-access-from-files"])
        page=await (await browser.new_context()).new_page()
        await page.goto("file://"+HTML); await page.wait_for_timeout(1000)
        await page.locator("#fileInput").set_input_files(IMG)
        try:
            await page.wait_for_selector("#cropSkip",timeout=8000); await page.click("#cropSkip")
        except: pass
        await page.wait_for_timeout(2000)
        meta=await page.evaluate("""({t1,t2})=>{
            state.gray.silkThreshold=t1; state.gray.maskThreshold=t2; updateProcess();
            const out={};
            for(const k of Object.keys(state.layers)){
                const L=state.layers[k];
                let n=0; const d=L.data;
                for(let i=0;i<d.length;i+=4) if(d[i+3]>128) n++;
                const c=document.createElement('canvas'); c.width=L.width; c.height=L.height;
                const ctx=c.getContext('2d'); const im=ctx.createImageData(L.width,L.height);
                im.data.set(L.data); ctx.putImageData(im,0,0);
                out[k]={png:c.toDataURL('image/png'), pct:+(n/(L.width*L.height)*100).toFixed(2)};
            }
            return out;
        }""", {"t1":T1,"t2":T2})
        result={}
        for k,v in meta.items():
            open(os.path.join(OUTDIR,k+'.png'),'wb').write(base64.b64decode(v['png'].split(',',1)[1]))
            result[k]=v['pct']
        info={"silkThreshold":T1,"maskThreshold":T2,"coverage_pct":result}
        open(os.path.join(OUTDIR,'meta.json'),'w').write(json.dumps(info,ensure_ascii=False,indent=2))
        print(json.dumps(info,ensure_ascii=False))
        await browser.close()

asyncio.run(main())
