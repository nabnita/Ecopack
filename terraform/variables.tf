variable "aws_region" {
  description = "AWS region where EcoPack AI is deployed"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Project identifier for resource tagging"
  type        = string
  default     = "EcoPack-AI"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "production"
}

variable "instance_name" {
  description = "Name tag for the EC2 instance"
  type        = string
  default     = "ecopack-server"
}

variable "instance_type" {
  description = "EC2 instance type (existing: m7i-flex.large)"
  type        = string
  default     = "m7i-flex.large"
}

variable "ami_id" {
  description = "Ubuntu Server 24.04 LTS AMI ID in us-east-1 (ignored after import)"
  type        = string
  default     = "ami-0e86e20dae9224db8"
}

variable "key_name" {
  description = "EC2 key pair name for SSH access (optional if using EC2 Instance Connect)"
  type        = string
  default     = ""
}

variable "vpc_id" {
  description = "VPC ID where the security group resides (leave empty for default VPC)"
  type        = string
  default     = ""
}

variable "ssh_cidr_blocks" {
  description = "CIDR blocks allowed for SSH access (restrict to your IP in production)"
  type        = list(string)
  default     = ["0.0.0.0/0"]
}

variable "app_port" {
  description = "Host port exposed by the EcoPack AI Docker container"
  type        = number
  default     = 8000
}
