output "bastion_public" {
  value = yandex_vpc_address.bastion_pub.external_ipv4_address[0].address
}

output "internal_app" {
  value = yandex_compute_instance.app-vm.network_interface[0].ip_address
}

output "internal_db" {
  value = yandex_compute_instance.db-vm.network_interface[0].ip_address
}

output "internal_bastion" {
  value = yandex_compute_instance.bastion-vm.network_interface[0].ip_address
}
