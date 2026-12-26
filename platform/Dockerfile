# ProOS's own copy of the platform (register 2148, ledger W18 step 1; Dave 19 Dec 07:17 "build our own image of HA and
# have the current full HA reskinned to look like our product"). The approved platform release, with the Pro 2.0 screens
# built in as its own screens — no developer mode, normal caching. A box runs it through the Supervisor's own
# custom-image setting; it moves only to a release ProOS has built and published here.
ARG BASE
FROM ${BASE}
COPY ctx/proos_frontend/hass_frontend /tmp/proos_hass_frontend
RUN set -eux; \
    FE="$(python3 -c 'import hass_frontend, os; print(os.path.dirname(hass_frontend.__file__))')"; \
    rm -rf "${FE:?}"/*; \
    cp -a /tmp/proos_hass_frontend/. "$FE"/; \
    rm -rf /tmp/proos_hass_frontend; \
    test -f "$FE/index.html"; grep -q "ProOS" "$FE/onboarding.html"
LABEL org.opencontainers.image.source="https://github.com/daveneill/proos2.0-addons" \
      org.opencontainers.image.title="ProOS platform" \
      org.opencontainers.image.description="The approved platform release with the ProOS screens built in"
