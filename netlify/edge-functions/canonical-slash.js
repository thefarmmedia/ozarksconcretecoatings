// Netlify normalizes slashes before matching _redirects. Handle only .html/
// at the edge so a clean .html request cannot redirect back to itself.
export default function canonicalSlash(request) {
  const url = new URL(request.url);
  if (!['GET', 'HEAD'].includes(request.method) || !/\.html\/+$/i.test(url.pathname)) return;
  let path = url.pathname.replace(/\/+$/, '');
  if (path === '/index.html') path = '/';
  if (path === '/floor-visualizer.html') path = '/colors.html';
  return Response.redirect('https://ozarksconcretecoatings.com' + path + url.search, 301);
}

export const config = { pattern: '^/[a-z0-9-]+[.]html/+$' };
