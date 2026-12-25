// The GIS portfolio used to live here. Its pages kept their paths, so the rest of the address comes along.
(() => {
  const gis = document.documentElement.dataset.gis;
  const known = ['projects', 'accessibility', 'privacy', 'login', 'logout', 'accessdenied', 'error', 'account', 'api', 'openapi', 'scalar', 'health', 'csp-report', 'img', 'samples'];
  const path = location.pathname.replace(/(.)\/$/, '$1');
  const here = path.split('/')[1].toLowerCase();
  if (known.includes(here)) location.replace(gis + path + location.search + location.hash);
})();
