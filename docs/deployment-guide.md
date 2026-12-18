# EcoPack AI — End-to-End Deployment Guide

## 1. Infrastructure (Terraform)
```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
terraform init
terraform import aws_security_group.ecopack_sg sg-095e059660d29ac64
terraform import aws_instance.ecopack_server i-0e3efa0b2ab6b1680
terraform plan
```

## 2. Server Setup & App Deployment (Ansible)
```bash
cd ansible
cp inventory.ini.example inventory.ini
ansible-playbook playbooks/setup.yml
ansible-playbook playbooks/docker_setup.yml
ansible-playbook playbooks/deploy_ecopack.yml --extra-vars "ecopack_groq_api_key=YOUR_KEY"
ansible-playbook playbooks/verify.yml
```

## 3. Desired-State Enforcement (Puppet)
```bash
sudo puppet apply --modulepath=puppet/modules puppet/manifests/site.pp
```

## 4. Monitoring (Nagios)
```bash
sudo nagios4 -v /etc/nagios4/nagios.cfg
sudo systemctl restart nagios4 apache2
```
Access Nagios UI securely via SSH tunnel:
```bash
ssh -L 8080:localhost:80 ubuntu@23.22.231.111
# Open http://localhost:8080/nagios4
```
