# Suivi du laboratoire et du service MPLS L3VPN

## Gestion des équipements

Le premier accès passe par la console locale des conteneurs. Le script `scripts/bootstrap.py` contrôle les 13 IP de l’inventaire Containerlab, vérifie les certificats et prépare un compte d’administration sur les neuf routeurs. Le secret reste sur LAB dans `~/.config/netops/eapi`, avec des droits 0600. Il ne faut publier ni ce fichier ni le répertoire `clab-netops/`.

Ansible lit directement `clab-netops/ansible-inventory.yml`. L’ancien inventaire à 15 entrées reste une référence d’adressage pour les VM et les contrôles de préparation. Le groupe `arista_ceos` hérite des paramètres HTTPS du dossier `playbooks/group_vars`. Le fichier de P1 dans `host_vars` identifie le futur réflecteur.

Sur LAB, exporter `PATH="$HOME/.local/bin:$PATH"` et se placer dans `~/Reseau-NetOps`. À la création du lab, lancer `python3 scripts/bootstrap.py`. Pour vérifier à tout moment l’identité et la version des équipements, lancer `ansible-playbook playbooks/access.yml`. Un ping de gestion prouve le chemin IP. Cette lecture vérifie en plus TLS, l’authentification et l’exécution d’une commande EOS.
