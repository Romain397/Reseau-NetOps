# Suivi du laboratoire et du service MPLS L3VPN

## Transport OSPF et LDP

Les neuf équipements ont répondu à la lecture HTTPS avec leur nom et leur version EOS 4.36.1F. La lecture seule était possible avant le passage en mode privilégié. L’écriture a nécessité `ansible_become_method: enable`.

Le playbook `ansible-playbook playbooks/core.yml` configure les cinq P et PE. Il annonce les loopbacks par OSPF, attend les voisins FULL, puis active LDP sur les liens du cœur et la loopback. P1 et P2 ont quatre voisins chacun, chaque PE en a deux. Cela représente sept sessions distinctes par protocole. Les accès CE restent hors du cœur.

Le premier contrôle LDP cherchait « Operational ». EOS affiche `State: oper` en texte. Après correction, le rejeu sur les cinq équipements donne zéro échec et zéro modification. `show mpls ldp bindings` montre les associations de labels et `show mpls route` les opérations de transfert. La présence de ces tables doit encore être confrontée à du trafic utilisateur.

## Gestion des équipements

Le premier accès passe par la console locale des conteneurs. Le script `scripts/bootstrap.py` contrôle les 13 IP de l’inventaire Containerlab, vérifie les certificats et prépare un compte d’administration sur les neuf routeurs. Le secret reste sur LAB dans `~/.config/netops/eapi`, avec des droits 0600. Il ne faut publier ni ce fichier ni le répertoire `clab-netops/`.

Ansible lit directement `clab-netops/ansible-inventory.yml`. L’ancien inventaire à 15 entrées reste une référence d’adressage pour les VM et les contrôles de préparation. Le groupe `arista_ceos` hérite des paramètres HTTPS du dossier `playbooks/group_vars`. Le fichier de P1 dans `host_vars` identifie le futur réflecteur.

## Deux intranets sur le même cœur

Le playbook `ansible-playbook playbooks/vpn.yml` établit les trois sessions VPNv4 de P1, place les interfaces PE–CE dans leur VRF et lance les quatre sessions eBGP. P2 transporte les paquets sans participer au BGP. Les RD suivent la convention du dépôt. Le suffixe du RT identifie la filiale et la loopback du PE distingue les origines.

| Site | VRF | RD | RT import et export | LAN annoncé |
|---|---|---|---|---|
| A Paris | TENANT_1 | 10.255.0.11:100 | 65000:100 | 10.10.10.0/24 |
| A Avignon | TENANT_1 | 10.255.0.12:100 | 65000:100 | 10.10.20.0/24 |
| B Paris | TENANT_2 | 10.255.0.11:200 | 65000:200 | 10.20.10.0/24 |
| B Bordeaux | TENANT_2 | 10.255.0.13:200 | 65000:200 | 10.20.20.0/24 |

Exemple observé sur PE-PAR avec `show ip route vrf TENANT_1` — la route 10.10.20.0/24 arrive par iBGP avec la loopback 10.255.0.12 comme prochain saut. Le label interne désigne la VRF de sortie, le label LDP extérieur conduit au PE d’Avignon. Les valeurs des labels peuvent changer après reconstruction. P1 voit les quatre préfixes dans `show bgp vpn-ipv4 detail`. Les deux hôtes parisiens ont joint leur site distant et le second passage du playbook VPN a donné zéro modification.

Sur LAB, exporter `PATH="$HOME/.local/bin:$PATH"` et se placer dans `~/Reseau-NetOps`. À la création du lab, lancer `python3 scripts/bootstrap.py`. Pour vérifier à tout moment l’identité et la version des équipements, lancer `ansible-playbook playbooks/access.yml`. Un ping de gestion prouve le chemin IP. Cette lecture vérifie en plus TLS, l’authentification et l’exécution d’une commande EOS.
