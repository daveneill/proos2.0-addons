# ProOS's copy of the platform's observer (register 2307, Dave 2 Jan 09:13 / 09:33): the box's status page on port
# 4357 in ProOS's look. The platform's own observer program, unchanged (Apache 2.0); only its page is ProOS's.
ARG BASE
FROM ${BASE}
# the base image has no shell (only the program) — our page files are laid over its own; the page uses only ours
COPY www /usr/share/www
LABEL org.opencontainers.image.title="ProCore status page" \
      org.opencontainers.image.source="https://github.com/daveneill/proos2.0-addons" \
      org.opencontainers.image.licenses="Apache License 2.0"
