# Troubleshooting Guide

| Issue | Likely Cause | Solution |
| :--- | :--- | :--- |
| `terraform plan` wants to replace EC2 | Resources not imported yet | Run `terraform import` for `sg-095e059660d29ac64` and `i-0e3efa0b2ab6b1680` first |
| `docker build` fails or slow | Missing `.dockerignore` | Verify `.dockerignore` excludes `venv/`, `.git/`, and `terraform/` |
| `ecopack-container` unhealthy | App crashed or port `7860` not listening | Check `docker logs ecopack-container` |
| Nagios `container` check fails | `nagios` user not in `docker` group | Run `sudo usermod -aG docker nagios && sudo systemctl restart nagios4` |
| Nagios UI unreachable | Port 80 blocked in SG | Use SSH tunnel: `ssh -L 8080:localhost:80 ubuntu@23.22.231.111` |
