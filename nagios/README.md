# Nagios — EcoPack AI Infrastructure & Application Monitoring

## Installation on Ubuntu 24.04 (EC2)
```bash
sudo apt update
sudo apt install -y nagios4 nagios-plugins-contrib apache2-utils
sudo usermod -aG docker nagios
```

## Deploy Configurations
```bash
sudo cp nagios/scripts/check_ecopack.sh /usr/local/lib/nagios/plugins/check_ecopack.sh
sudo chmod +x /usr/local/lib/nagios/plugins/check_ecopack.sh
sudo cp nagios/configs/ecopack-host.cfg /etc/nagios4/conf.d/
sudo cp nagios/configs/services.cfg /etc/nagios4/conf.d/

# Validate Nagios configuration and restart
sudo nagios4 -v /etc/nagios4/nagios.cfg
sudo systemctl restart nagios4 apache2
```

## Failure & Recovery Demonstration
```bash
# 1. Stop container to trigger CRITICAL alert
docker stop ecopack-container
# Wait ~1-2 minutes and observe CRITICAL in Nagios UI (Services)

# 2. Restart container to demonstrate RECOVERY
docker start ecopack-container
# Observe status returning to OK in Nagios UI
```
