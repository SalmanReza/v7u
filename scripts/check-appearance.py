"""Offline bilingual theme, font, automatic switching, and local reading pack tests."""
import argparse,runpy,json
from datetime import datetime
from pathlib import Path
parser=argparse.ArgumentParser()
parser.add_argument('--chromium')
parser.add_argument('--screens',type=Path)
args=parser.parse_args()
ui=runpy.run_path(str(Path(__file__).with_name('check-layout.py')))
def clock(hour):
    p.clock.set_fixed_time(datetime.fromisoformat('2026-12-21T'+hour+':00+06:00'))
def open_settings():
    p.locator('#settingsToggle').press('Enter')
    p.locator('#preferencesIndex button').nth(2).click()
    p.wait_for_timeout(400)
def choose(id,value):
    p.select_option('#'+id,value)
def mode(value):
    p.wait_for_function('v=>document.body.dataset.mode===v',arg=value,timeout=12000)
with ui['sync_playwright']() as pw:
    b=pw.chromium.launch(executable_path=args.chromium)
    p=b.new_page(viewport=dict(width=1600,height=1000),timezone_id='Asia/Dhaka')
    p.set_default_timeout(90000)
    p.on('pageerror',lambda e:print(str(e),flush=True))
    clock('22:07')
    ui['fixture'](p,'en','inter','Forest',motion=True)
    open_settings()
    assert p.input_value('#themeSelect')=='Evergreen'
    for lang,selector in [('en','enFontSelect'),('bn','uiFontSelect')]:
        if lang=='bn': choose('languageSelect',lang)
        assert p.locator('#themePreview button').count()==20
        assert p.locator('#themeSelect option').count()==20
        grid=p.locator('#themePreview button')
        for i in range(20):
            name=grid.nth(i).get_attribute('data-theme')
            grid.nth(i).evaluate('el=>el.click()')
            mode('dark' if i<10 else 'light')
            assert p.input_value('#themeSelect')==name
            assert grid.nth(i).get_attribute('aria-pressed')=='true'
            assert 'undefined' not in grid.nth(i).inner_text()
        fonts=p.locator('#'+selector+' option').evaluate_all('els=>els.map(e=>e.value)')
        assert len(fonts)==11
        for font in fonts[1:]:
            choose(selector,font)
            assert p.evaluate("""async id=>{
              const sample=document.querySelector(id)
              const family=sample.style.fontFamily.split(',')[0];
              const faces=await document.fonts.load('16px '+family,sample.innerText)
              return faces.length>0&&faces.every(f=>f.status==='loaded')
            }""",'#'+lang+'Sample'),font
        choose(selector,'space' if lang=='en' else 'hind')
        p.locator('#themePreview [data-theme="'+('Midnight' if lang=='en' else 'Porcelain')+'"]').click()
        assert len(set(grid.evaluate_all("els=>els.map(b=>b.querySelector('svg').innerHTML)")))==20
        if args.screens:
            p.mouse.move(5,5)
            p.locator('#preference-2').screenshot(path=args.screens/('Appearance-'+lang+'.png'),animations='disabled')
        print('PASS',lang,'theme gallery and 10 local font families',flush=True)
    p.locator('#themeFade').check()
    choose('themeMode','solar')
    choose('nightTheme','Evergreen')
    choose('dayTheme','Lagoon')
    mode('dark')
    assert p.locator('#themeSchedule').inner_text()
    clock('07:41')
    p.reload()
    mode('light')
    p.wait_for_function("document.querySelectorAll('.sp-bezel text').length===24")
    open_settings()
    assert p.input_value('#enFontSelect')=='space' and p.input_value('#uiFontSelect')=='hind'
    assert p.locator('#themeFade').is_checked()
    assert p.input_value('#themeMode')=='solar' and p.input_value('#dayTheme')=='Lagoon'
    if args.screens:p.locator('#preference-2').screenshot(path=args.screens/'Automatic-bn.png',animations='disabled')
    choose('themeMode','system')
    for value in ('dark','light'):
        p.emulate_media(color_scheme=value)
        mode(value)
    choose('themeMode','manual')
    assert p.input_value('#themeSelect')=='Porcelain'
    print('PASS sunrise, sunset, Windows, manual and persistence',flush=True)
    assert not p.locator('#editionFile').count()
    p.keyboard.press('Escape')
    p.wait_for_function("document.querySelector('#dailyNote .blessed-tr')?.lang==='bn'")
    assert not ui['errors'],ui['errors']
    print('PASS bundled Bengali',flush=True)
    b.close()
    ui['server'].shutdown()
