# Puppet — EcoPack AI Desired-State Configuration

Enforces ongoing desired state on `ecopack-server` (required packages, `docker` service running/enabled, `/opt/ecopack` permissions, and `/etc/ecopack/deployment.info`).

## Architecture Choice (Single EC2)
- **Recommended for Single EC2:** Masterless `puppet apply` (zero JVM overhead, saves ~1.5 GB RAM).
- **Full Server/Agent Mode:** Co-located Puppet Server + Agent on `ecopack-server` (tune JVM heap in `/etc/default/puppetserver` to `-Xms512m -Xmx512m`).

## Running Masterless (`puppet apply`)
```bash
sudo apt update && sudo apt install -y puppet
sudo puppet apply --modulepath=puppet/modules puppet/manifests/site.pp
```

## Puppet Server & Agent Registration (Optional Full Mode)
1. Install `puppetserver` and `puppet-agent`, then start `puppetserver`.
2. On the agent: `sudo /opt/puppetlabs/bin/puppet agent -t` (generates CSR).
3. On the server: `sudo /opt/puppetlabs/bin/puppetserver ca list` and `sudo /opt/puppetlabs/bin/puppetserver ca sign --all`.
4. Re-run `sudo /opt/puppetlabs/bin/puppet agent -t` to apply the catalog.

## Demonstrating Configuration Enforcement (Drift Remediation)
```bash
# 1. Simulate drift by deleting the managed metadata file
sudo rm -f /etc/ecopack/deployment.info

# 2. Run Puppet to automatically restore desired state
sudo puppet apply --modulepath=puppet/modules puppet/manifests/site.pp
cat /etc/ecopack/deployment.info
```
