// Puts the engine inside the page: one file that opens anywhere. Run: node vivo/armar.js
const fs = require('fs'), path = require('path'), at = f => path.join(__dirname, f), tag = '<script src="nucleo.js"></script>', t = fs.readFileSync(at('pagina.html'), 'utf8');
if (t.split(tag).length !== 2) throw Error('the page must load the engine exactly once');
for (const f of ['geometria-en-movimiento.html', '../docs/geometria-en-movimiento.html']) fs.writeFileSync(at(f), t.replace(tag, () => '<script>\n' + fs.readFileSync(at('nucleo.js'), 'utf8') + '</script>')); // the second one is the site's
