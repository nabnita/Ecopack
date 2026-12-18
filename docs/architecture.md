# EcoPack AI — DevOps Architecture

## End-to-End DevOps Workflow

```mermaid
flowchart LR
    Dev["Developer / GitHub\n(nabnita/Ecopack)"] -->|"1. IaC State & SG"| TF["Terraform\n(us-east-1)"]
    TF -->|"Manages Existing EC2"| EC2["AWS EC2\necopack-server\n(i-0e3efa0b2ab6b1680)"]
    Dev -->|"2. Playbooks"| ANS["Ansible\n(Setup & Deploy)"]
    ANS -->|"Configures & Builds"| DOC["Docker\n(ecopack-ai -> ecopack-container\n8000:7860)"]
    DOC -->|"Runs on"| EC2
    PUP["Puppet\n(Desired-State Enforcement)"] -->|"Enforces Packages, Docker & Perms"| EC2
    NAG["Nagios\n(Infrastructure & /health Monitoring)"] -->|"Monitors CPU, Mem, Disk, Docker & /health"| DOC
```

## Tool Responsibilities

| Tool | Responsibility |
| :--- | :--- |
| **Terraform** | Imports and manages AWS EC2 (`i-0e3efa0b2ab6b1680`) and Security Group (`sg-095e059660d29ac64`) without creating duplicate paid resources. |
| **Ansible** | Automates Ubuntu setup, Docker installation, Git pull, `.env` rendering, Docker image build, and container deployment/verification. |
| **Docker** | Packages EcoPack AI (`python:3.11-slim`, FastAPI, Uvicorn on `:7860`, mapped to `:8000`) with `.dockerignore` and `HEALTHCHECK`. |
| **Puppet** | Enforces ongoing desired state (base packages, `docker` service running/enabled, `/opt/ecopack` permissions, `/etc/ecopack/deployment.info`). |
| **Nagios** | Monitors EC2 host resources (CPU, memory, disk), Docker service, `ecopack-container`, and `GET /health` endpoint. |
