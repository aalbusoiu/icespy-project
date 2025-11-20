# Docker

This directory contains docker and docker compose files.

[Back to Implementation Overview](../)

[Back to Overview](../../)

---

**`api/docker-compose.yml`**: Sets up a container running the Smart Winterservice API as a service. Run it once with `docker compose up -d` to set it up and have it run automatically in the background.

**`application_server/Dockerfile`**: Sets up a docker container with some c++ dependencies, originally intended for the c++ based algorithm.

**`thingsboard/docker-compose.yml`**: Sets up a docker container with a thingsboard instance, which is needed to code thingsboard extensions.
