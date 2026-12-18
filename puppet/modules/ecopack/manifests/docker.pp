# Class: ecopack::docker
# Ensures Docker and required base packages are installed and running.
class ecopack::docker {
  $base_packages = ['curl', 'git', 'ca-certificates']

  package { $base_packages:
    ensure => installed,
  }

  package { 'docker.io':
    ensure  => installed,
    require => Package[$base_packages],
  }

  service { 'docker':
    ensure  => running,
    enable  => true,
    require => Package['docker.io'],
  }
}
