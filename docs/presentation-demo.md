# University Presentation & Demo Checklist

## Live Demo Flow
1. **Docker:** Show `docker ps` (`ecopack-container` healthy on `8000:7860`) and `curl http://localhost:8000/health`.
2. **Terraform:** Show `terraform state list` and `terraform plan` (no destructive changes).
3. **Ansible:** Run `ansible-playbook playbooks/verify.yml` to demonstrate idempotent verification.
4. **Puppet:** Delete `/etc/ecopack/deployment.info`, run `sudo puppet apply --modulepath=puppet/modules puppet/manifests/site.pp`, and show automatic restoration.
5. **Nagios:** Open `http://localhost:8080/nagios4` (via SSH tunnel), run `docker stop ecopack-container` to show `CRITICAL`, then `docker start ecopack-container` to show `OK` recovery.

## Screenshots to Capture
1. EcoPack AI web UI (`http://23.22.231.111:8000`) and `/health` JSON response.
2. `docker ps` showing `(healthy)` status.
3. `terraform state list` and `terraform plan` output.
4. `ansible-playbook playbooks/verify.yml` output (`failed=0`).
5. Puppet drift remediation (`Notice: Applied catalog`).
6. Nagios Services dashboard showing `OK`, `CRITICAL` (stopped), and `OK` (recovered).
