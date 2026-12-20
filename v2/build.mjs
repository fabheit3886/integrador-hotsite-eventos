import { compile } from 'sass'
import { mkdirSync, copyFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'

const out = 'static/dist'
mkdirSync(out, {recursive:true})
for (const font of ['roboto','roboto-condensed']) {
  const root = 'node_modules/@fontsource-variable/' + font
  copyFileSync(root + '/files/' + font + '-latin-wght-normal.woff2', out + '/' + font + '.woff2')
  copyFileSync(root + '/LICENSE', out + '/' + font + '-LICENSE.txt')
}
// Sass processa somente os efeitos do festival. Tailwind recebe o resultado via stdin.
const input = `
@import "tailwindcss" source(none);
@source "./templates";
@source "./static/festival.js";
@plugin "daisyui" { themes: false; logs: false; }
@plugin "daisyui/theme" {
  name: "caju";
  default: true;
  color-scheme: dark;
  --color-base-100: #19191b;
  --color-base-200: #28282b;
  --color-base-300: #414144;
  --color-base-content: #fff;
  --color-primary: #f1ab4e;
  --color-primary-content: #19191b;
  --color-secondary: #ba2634;
  --color-secondary-content: #fff;
  --color-accent: #ffecad;
  --color-accent-content: #19191b;
  --color-neutral: #38383d;
  --color-neutral-content: #fff;
  --radius-box: 1rem;
  --radius-field: .6rem;
  --border: 1px;
}
@theme {
  --font-sans: Roboto, Arial, sans-serif;
  --font-display: Condensed, Impact, sans-serif;
}
` + compile('styles/festival.scss').css
const run = spawnSync('tailwindcss', ['-i','-','-o',out+'/app.css','--minify'],
 {shell:process.platform==='win32',input,stdio:['pipe','inherit','inherit']})
if (run.error) throw run.error
process.exitCode = run.status ?? 1
