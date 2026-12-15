// Standard Netlify rules ignore trailing slashes. Only match malformed file
// URLs and direct requests to the branded error document at the edge.
export default async function canonicalSlash(request, context) {
  const url = new URL(request.url);
  if (!['GET', 'HEAD'].includes(request.method)) return;
  if (/^\/404(?:\.html)?\/*$/.test(url.pathname)) {
    const page = await context.next();
    return new Response(page.body, { status: 404, headers: page.headers });
  }
  if (!/\.html\/+$/i.test(url.pathname)) return;
  let path = url.pathname.replace(/\/+$/, '');
  if (path === '/index.html') path = '/';
  if (path === '/floor-visualizer.html') path = '/colors.html';
  if (path === '/project-nixa-basement-gym.html') path = '/project-springfield-gray-garage.html';
  if (path === '/project-springfield-charcoal-garage.html') path = '/project-ozark-charcoal-garage.html';
  return Response.redirect('https://ozarksconcretecoatings.com' + path + url.search, 301);
}

export const config = { pattern: '^/([a-z0-9-]+[.]html/+|404([.]html)?/*)$' };
