output "instance_id" {
  description = "EC2 instance ID"
  value       = aws_instance.ecopack_server.id
}

output "public_ip" {
  description = "Public IP address of the EcoPack AI EC2 instance"
  value       = aws_instance.ecopack_server.public_ip
}

output "public_dns" {
  description = "Public DNS name of the EcoPack AI EC2 instance"
  value       = aws_instance.ecopack_server.public_dns
}

output "security_group_id" {
  description = "Security Group ID attached to the EC2 instance"
  value       = aws_security_group.ecopack_sg.id
}

output "app_url" {
  description = "EcoPack AI application URL"
  value       = "http://${aws_instance.ecopack_server.public_ip}:${var.app_port}"
}
