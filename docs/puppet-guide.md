# Puppet Guide

See [puppet/README.md](../puppet/README.md) for masterless `puppet apply` and Server/Agent registration details.

## Enforced Resources
- Packages: `curl`, `git`, `ca-certificates`, `docker.io`
- Service: `docker` (`running`, `enable => true`)
- Directories & Files: `/opt/ecopack` (`ubuntu:ubuntu`, `0755`), `/etc/ecopack/deployment.info`
