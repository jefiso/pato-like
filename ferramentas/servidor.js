// Servidor local sem dependências: deixa outras pessoas da mesma rede (Wi-Fi) jogarem no navegador.
// Uso: npm run servir   (ou: node ferramentas/servidor.js)
const http = require('http');
const fs = require('fs');
const os = require('os');
const path = require('path');
const PORTA = process.env.PORT || 8080;

http.createServer((req, res) => {
  if (req.url === '/' || req.url.startsWith('/?') || req.url === '/index.html') {
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
    fs.createReadStream(path.join(__dirname, '..', 'index.html')).pipe(res);
  } else {
    res.writeHead(404); res.end('Não encontrado');
  }
}).listen(PORTA, '0.0.0.0', () => {
  console.log('\nRougue Pato no ar! Abra no navegador:');
  console.log('  neste computador:  http://localhost:' + PORTA);
  for (const lista of Object.values(os.networkInterfaces()))
    for (const i of lista || [])
      if (i.family === 'IPv4' && !i.internal) console.log('  outros aparelhos:  http://' + i.address + ':' + PORTA);
  console.log('\n(Ctrl+C para parar. O Windows pode pedir para liberar o acesso na rede.)\n');
});
