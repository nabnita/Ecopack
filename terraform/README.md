# Terraform — EcoPack AI Infrastructure as Code

Manages the existing AWS EC2 infrastructure for **EcoPack AI** in `us-east-1` without creating duplicate instances or paid resources.

## Existing Resources Managed
| Resource | AWS ID | Terraform Address |
| :--- | :--- | :--- |
| EC2 Instance | `i-0e3efa0b2ab6b1680` | `aws_instance.ecopack_server` |
| Security Group | `sg-095e059660d29ac64` | `aws_security_group.ecopack_sg` |

## Safe Import Procedure

1. **Initialize Terraform:**
   ```bash
   cd terraform
   cp terraform.tfvars.example terraform.tfvars
   terraform init
   ```

2. **Import Existing Resources into State (no changes to AWS):**
   ```bash
   terraform import aws_security_group.ecopack_sg sg-095e059660d29ac64
   terraform import aws_instance.ecopack_server i-0e3efa0b2ab6b1680
   ```

3. **Verify State & Generate a Safe Plan:**
   ```bash
   terraform state list
   terraform plan
   ```
   Review the `terraform plan` output carefully. Both resources have `lifecycle { prevent_destroy = true }` to guard against accidental deletion.

## Safety Rules
- **Never** run `terraform destroy`.
- **Never** commit `terraform.tfstate`, `terraform.tfstate.backup`, `.terraform/`, or `terraform.tfvars` to Git.
- Always run `terraform plan` and review any diff before considering `terraform apply`.
