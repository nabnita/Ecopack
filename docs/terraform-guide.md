# Terraform Guide

See [terraform/README.md](../terraform/README.md) for the full import procedure.

## Key Safety Rules
- Always import `sg-095e059660d29ac64` and `i-0e3efa0b2ab6b1680` before running `terraform plan`.
- Never run `terraform destroy` (`prevent_destroy = true` is enabled).
- Never commit `terraform.tfvars` or `*.tfstate` files.
