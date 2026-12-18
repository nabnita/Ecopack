# -----------------------------------------------------------------------------
# EcoPack AI — Existing AWS Infrastructure Management
#
# IMPORTANT:
#   This configuration is designed to IMPORT and manage the existing EC2
#   instance (i-0e3efa0b2ab6b1680) and security group (sg-095e059660d29ac64).
#   Do NOT run `terraform apply` before importing both resources into state.
#   Do NOT run `terraform destroy`.
# -----------------------------------------------------------------------------

data "aws_vpc" "selected" {
  id      = var.vpc_id != "" ? var.vpc_id : null
  default = var.vpc_id == "" ? true : null
}

resource "aws_security_group" "ecopack_sg" {
  name        = "ecopack-sg"
  description = "Security group for EcoPack AI server (SSH + FastAPI)"
  vpc_id      = data.aws_vpc.selected.id

  ingress {
    description = "SSH access"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = var.ssh_cidr_blocks
  }

  ingress {
    description = "EcoPack AI HTTP application port"
    from_port   = var.app_port
    to_port     = var.app_port
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    description = "Allow all outbound traffic"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.instance_name}-sg"
  }

  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_instance" "ecopack_server" {
  ami                    = var.ami_id
  instance_type          = var.instance_type
  key_name               = var.key_name != "" ? var.key_name : null
  vpc_security_group_ids = [aws_security_group.ecopack_sg.id]

  tags = {
    Name = var.instance_name
  }

  lifecycle {
    prevent_destroy = true
    # Prevent accidental replacement if AMI, key_name, or user_data differ from defaults
    ignore_changes = [
      ami,
      key_name,
      user_data,
    ]
  }
}
