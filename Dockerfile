# This Dockerfile was intentionally left minimal to avoid accidental builds
# The project is containerized via the `docker-compose.yml` which defines
# `backend` (Python/Flask) and `frontend` (React -> nginx) services.

FROM alpine:3.18

CMD ["/bin/sh", "-c", "echo 'Use docker-compose to build services (see docker-compose.yml)'; sleep infinity"]
