// Convierte un HTML local a PDF con el Chromium preinstalado: node html_a_pdf.js entrada.html salida.pdf
const { chromium } = require('playwright');
(async () => {
  const [entrada, salida] = process.argv.slice(2);
  const nav = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--no-sandbox'] });
  const pag = await nav.newPage();
  await pag.goto('file://' + entrada, { waitUntil: 'networkidle' });
  await pag.pdf({ path: salida, preferCSSPageSize: true, printBackground: true });
  await nav.close();
})();
