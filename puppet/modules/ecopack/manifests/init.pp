# Class: ecopack
# Enforces desired system state for EcoPack AI without conflicting with Ansible deployments.
class ecopack (
  String $app_dir        = '/opt/ecopack',
  String $container_name = 'ecopack-container',
  Integer $host_port     = 8000,
) {
  contain ecopack::docker
  contain ecopack::application

  Class['ecopack::docker']
  -> Class['ecopack::application']
}
