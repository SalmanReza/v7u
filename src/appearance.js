import { APP_THEMES } from './plate-theme.js';
import { sanitizeUiFont, sanitizeEnFont, isEnglishFont, migrateFont } from './ui-fonts.js';

const legacy = new Map(Object.entries({
  Forest:'Evergreen', Ivory:'Parchment', 'Mist Blue':'Glacier', Rose:'Sakura',
  'Desert Night':'Arabian Night','Indigo Dusk':'Imperial','Emerald Night':'Abyss',
  'Charcoal Copper':'Carbon','Deep Plum':'Eclipse','Pearl Mint':'Lagoon',
  Linen:'Platinum','Dawn Peach':'Sunrise','Sky Lilac':'Lavender'
}));
const find = (name, mode) => APP_THEMES.find(t=>t[0]===(legacy.get(name)||name)&&(!mode||t[1]===mode))?.[0];
export function normalizeAppearance(s={}) {
  const old = migrateFont(s);
  const theme=find(s.theme)||'Obsidian';
  const fontEn=sanitizeEnFont(s.fontEn ?? (isEnglishFont(old)?old:s.enFont));
  const fontBn=sanitizeUiFont(s.fontBn ?? (!isEnglishFont(old)&&old!=='system'?old:s.uiFont));
  return {
    theme,manualTheme:find(s.manualTheme)||theme,
    dayTheme:find(s.dayTheme,'light')||find(theme,'light')||'Porcelain',
    nightTheme:find(s.nightTheme,'dark')||find(theme,'dark')||'Midnight',
    themeMode:['solar','system'].includes(s.themeMode)?s.themeMode:'manual',
    themeFade:s.themeFade===true,fontEn,fontBn,font:s.language==='bn'?fontBn:fontEn
  };
}
export function resolveAppearance(s, now, today, tomorrow, dark) {
  const fixed={theme:s.manualTheme,next:null};
  if(s.themeMode==='manual') return fixed;
  if(s.themeMode==='system') return {theme:dark?s.nightTheme:s.dayTheme,next:null};
  // Prayer offsets and polar calculation fallbacks must not shift the sky.
  const solar=(t,key,legacyKey)=>t && (key in t ? t[key] : t[legacyKey]);
  const rise=solar(today,'solarRise','sunrise'),set=solar(today,'solarSet','sunset');
  if(rise==null || set==null || !(rise<set)) return fixed;
  const day=now>=rise && now<set;
  const next=day?set:now<rise?rise:solar(tomorrow,'solarRise','sunrise');
  return {theme:day?s.dayTheme:s.nightTheme,next:next>now?next:null,target:day?s.nightTheme:s.dayTheme};
}
