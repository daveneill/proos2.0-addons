/* ProOS — 2269b: the Dashboard page's starter. The platform stamps a custom page's address once, when it starts, so a
   Core update to the page itself was not seen until the platform restarted. This starter never changes; it asks Core
   for the current pages version each time and loads that copy of the page. */
fetch("/proos_ui/version.txt", { cache: "no-store" })
  .then((r) => (r.ok ? r.text() : String(Date.now())))
  .catch(() => String(Date.now()))
  .then((v) => import("/proos_ui/proos-dashboard-view.js?v=" + encodeURIComponent(String(v).trim())));
