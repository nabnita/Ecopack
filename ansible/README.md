# Ansible — EcoPack AI Server Configuration & Deployment

Automates Ubuntu package setup, Docker installation, GitHub repository sync, `.env` rendering, Docker image building, container deployment, and HTTP `/health` verification.

## Responsibility Split (Ansible vs Puppet)
- **Ansible:** Initial server setup, Git pull, `.env` templating, Docker image build, and container deployment/restarts.
- **Puppet:** Ongoing desired-state enforcement (required packages, `docker` service state, directory/config permissions).

## Execution Modes
1. **Local Controller on EC2 (Single-Server Demo):**
   ```bash
   sudo apt update && sudo apt install -y ansible
   cd ansible
   cp inventory.ini.example inventory.ini
   ```
2. **Remote Control Machine (via SSH):**
   Uncomment Option B in `inventory.ini` with your EC2 public IP (`23.22.231.111`) and SSH key path.

## Running the Playbooks
```bash
ansible-playbook playbooks/setup.yml
ansible-playbook playbooks/docker_setup.yml
ansible-playbook playbooks/deploy_ecopack.yml --extra-vars "ecopack_groq_api_key=YOUR_KEY"
ansible-playbook playbooks/verify.yml
```
