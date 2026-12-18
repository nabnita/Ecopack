# Class: ecopack::application
# Enforces desired directory permissions and metadata for EcoPack AI.
class ecopack::application {
  file { $ecopack::app_dir:
    ensure => directory,
    owner  => 'ubuntu',
    group  => 'ubuntu',
    mode   => '0755',
  }

  file { '/etc/ecopack':
    ensure => directory,
    owner  => 'root',
    group  => 'root',
    mode   => '0755',
  }

  file { '/etc/ecopack/deployment.info':
    ensure  => file,
    owner   => 'root',
    group   => 'root',
    mode    => '0644',
    content => template('ecopack/ecopack-info.erb'),
    require => File['/etc/ecopack'],
  }
}
