const http = require('http');
const url = require('url');

const server = http.createServer((req, res) => {
  const parsedUrl = url.parse(req.url, true);
  
  if (parsedUrl.pathname === '/warn') {
    const userUri = parsedUrl.query.uri || '';
    
    // VULNERABLE CODE: Direct inclusion of user input in header
    res.writeHead(303, {
      'Location': 'https://test.egsasha.com:443' + userUri,
      'Content-Type': 'text/html',
      'X-Frame-Options': 'SAMEORIGIN',
      'X-XSS-Protection': '1; mode=block',
      'X-Content-Type-Options': 'nosniff',
      'Content-Security-Policy': "frame-ancestors 'self'"
    });
    
    res.end('<html><body>Redirecting...</body></html>');
  } else {
    res.writeHead(200, {'Content-Type': 'text/html'});
    res.end('<html><body>Test server running</body></html>');
  }
});

server.listen(8010, () => {
  console.log('Vulnerable server running on port 8010');
});