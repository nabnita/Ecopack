# Ansible Guide

See [ansible/README.md](../ansible/README.md) for inventory and playbook details.

## Playbooks
- `playbooks/setup.yml` — Installs `git`, `curl`, `ca-certificates`, `gnupg`, `python3-pip`.
- `playbooks/docker_setup.yml` — Installs `docker.io` and enables `docker`.
- `playbooks/deploy_ecopack.yml` — Pulls repo, templates `.env`, builds `ecopack-ai`, and starts `ecopack-container`.
- `playbooks/verify.yml` — Checks container state and `GET http://localhost:8000/health`.
