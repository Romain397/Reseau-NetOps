# Suivi du laboratoire et du service MPLS L3VPN

**Les deux intranets ont été reconstruits et vérifiés ensemble en 8 min 38 s.**
Le chronomètre est parti sur LAB avec les images déjà présentes, avant la sauvegarde et la suppression du réseau existant. Il s’est arrêté après les quatre trajets autorisés et les huit tests croisés. Chaque intranet était donc opérationnel au plus tard à 8 min 38 s, avec une marge de 11 min 22 s sur le seuil de 20 minutes. Il s’agit d’une mesure commune sur cette VM.

| Étape du cycle complet | Durée de l’étape | Temps cumulé |
|---|---:|---:|
| Précontrôles, sauvegarde et suppression de netops | 14 s | 14 s |
| Déploiement des 13 conteneurs et des 15 liens | 5 min 36 s | 5 min 50 s |
| Amorçage HTTPS des neuf équipements | 9 s | 5 min 59 s |
| Configuration Ansible du cœur et des VPN | 1 min 46 s | 7 min 45 s |
| Vérifications par couche et tests clients | 53 s | **8 min 38 s** |

La révision [e2cbef4](https://github.com/Romain397/Reseau-NetOps/commit/e2cbef4) a été exécutée avec `bash scripts/rebuild.sh --confirm-netops`. Le script a recréé l’inventaire et les certificats. Aucun réglage manuel des routeurs n’a été nécessaire pendant le cycle. Le fichier d’annotations TopoViewer était identique après le test. EdgeShark, Ghostwire et le conteneur de dessin sont restés actifs.

LAB utilise Ubuntu 24.04.4 LTS, Containerlab 0.82.0, Docker 29.7.2, cEOS 4.36.1F et ansible-core 2.21.3. Les modules Linux `mpls_router` et `mpls_iptunnel` ont été chargés sur LAB après installation de `linux-modules-extra` pour le noyau actif. La capture ci-dessous établit le passage du trafic MPLS. La nécessité de ces modules pour cette image cEOS n’a pas été démontrée séparément.

## Ce que montre la capture sur PE-PAR

Après reconstruction, deux séries de pings ont été observées sur eth1 de PE-PAR, côté P1. Le filtre de capture était `ether proto 0x8847`. Les valeurs ci-dessous résument les paquets ICMP observés.

| Trajet | Label extérieur à l’aller | Label VPN à l’aller | Label restant au retour sur PE-PAR |
|---|---:|---:|---:|
| A Paris vers Avignon | 100003 | 116384 | 116384 |
| B Paris vers Bordeaux | 100000 | 116384 | 116385 |

Les PE d’Avignon et de Bordeaux peuvent attribuer le même numéro de label VPN, chacun pour sa propre table locale. Au retour, le PE parisien doit distinguer deux VRF. Il utilise donc deux labels différents. Sur le dernier saut, le routeur P a déjà retiré le label de transport. Les numéros observés sont des exemples et peuvent changer au prochain déploiement.

## Reproductibilité et idempotence

Après le rejeu, `playbooks/checkup.yml` a de nouveau validé l’ensemble des couches et les douze trajets. Les comptes rendus de ces deux passages sont conservés sur LAB sous `reports/replay-service.log` et `reports/checkup-after-replay.log`.

Le [bilan de preuves](tests/service-l3vpn.json) regroupe les durées, les douze résultats du contrôle de trafic, les extraits de tables après reconstruction et les deux exemples de paquets. Les journaux détaillés sont conservés sur LAB sous `reports/rebuild.IE516o5z/`.

La reconstruction complète a recréé un service conforme aux contrôles. Un second passage de `ansible-playbook playbooks/site.yml` sur le réseau configuré a ensuite donné `changed=0`, `unreachable=0` et `failed=0` sur chacun des neuf routeurs. Ce résultat porte sur les playbooks de provisionnement. Une reconstruction ou une régénération du secret n’entre pas dans cette mesure. Le rejeu seul ne prouve pas l’absence de toute ligne de configuration ajoutée hors du dépôt.

Les contrôles historiques IP et OSPF sont aussi repassés à **91/91** après adaptation des pings des PE au contexte de chaque VRF. Le suivi des deux premières journées s’arrête ici. La supervision, les essais de panne et la démonstration de changement de LAN restent des travaux distincts.

## Transport OSPF et LDP

Les neuf équipements ont répondu à la lecture HTTPS avec leur nom et leur version EOS 4.36.1F. La lecture seule était possible avant le passage en mode privilégié. L’écriture a nécessité `ansible_become_method: enable`.

Le playbook `ansible-playbook playbooks/core.yml` configure les cinq P et PE. Il annonce les loopbacks par OSPF, attend les voisins FULL, puis active LDP sur les liens du cœur et la loopback. P1 et P2 ont quatre voisins chacun, chaque PE en a deux. Cela représente sept sessions distinctes par protocole. Les accès CE restent hors du cœur.

Le premier contrôle LDP cherchait « Operational ». EOS affiche `State: oper` en texte. Après correction, le rejeu sur les cinq équipements donne zéro échec et zéro modification. `show mpls ldp bindings` montre les associations de labels et `show mpls route` les opérations de transfert. Les tests de trafic ci-dessous complètent la lecture de ces tables.

## Gestion des équipements

Le premier accès passe par la console locale des conteneurs. Le script `scripts/bootstrap.py` contrôle les 13 IP de l’inventaire Containerlab, vérifie les certificats et prépare un compte d’administration sur les neuf routeurs. Le secret reste sur LAB dans `~/.config/netops/eapi`, avec des droits 0600. Il ne faut publier ni ce fichier ni le répertoire `clab-netops/`.

Ansible lit directement `clab-netops/ansible-inventory.yml`. L’ancien inventaire à 15 entrées reste une référence d’adressage pour les VM et les contrôles de préparation. Le groupe `arista_ceos` hérite des paramètres HTTPS du dossier `playbooks/group_vars`. Le fichier de P1 dans `host_vars` identifie le réflecteur.

## Deux intranets sur le même cœur

Le playbook `ansible-playbook playbooks/vpn.yml` établit les trois sessions VPNv4 de P1, place les interfaces PE–CE dans leur VRF et lance les quatre sessions eBGP. P2 transporte les paquets sans participer au BGP. Les RD suivent la convention du dépôt. Le suffixe du RT identifie la filiale et la loopback du PE distingue les origines.

| Site | VRF | RD | RT import et export | LAN annoncé |
|---|---|---|---|---|
| A Paris | TENANT_1 | 10.255.0.11:100 | 65000:100 | 10.10.10.0/24 |
| A Avignon | TENANT_1 | 10.255.0.12:100 | 65000:100 | 10.10.20.0/24 |
| B Paris | TENANT_2 | 10.255.0.11:200 | 65000:200 | 10.20.10.0/24 |
| B Bordeaux | TENANT_2 | 10.255.0.13:200 | 65000:200 | 10.20.20.0/24 |

Exemple observé sur PE-PAR avec `show ip route vrf TENANT_1` — la route 10.10.20.0/24 arrive par iBGP avec la loopback 10.255.0.12 comme prochain saut. Le label interne désigne la VRF de sortie, le label LDP extérieur conduit au PE d’Avignon. Les valeurs des labels peuvent changer après reconstruction. P1 voit les quatre préfixes dans `show bgp vpn-ipv4 detail`. Les deux hôtes parisiens ont joint leur site distant et le second passage du playbook VPN a donné zéro modification.

## Refaire les vérifications sur LAB

Se placer dans `~/Reseau-NetOps` et exécuter `export PATH="$HOME/.local/bin:$PATH"`. Le [cycle de reconstruction](reconstruction.md) lance déjà l’amorçage. Sur le service actif, choisir le contrôle voulu.

| Depuis le terminal de LAB | Ce qu’on apprend |
|---|---|
| `ansible-inventory --graph` | Containerlab classe les neuf routeurs et les quatre hôtes dans deux groupes. |
| `ansible-playbook playbooks/access.yml` | Les certificats, les comptes et les noms des neuf routeurs correspondent. |
| `ansible-playbook playbooks/checkup.yml` | Les contrôles suivent l’ordre OSPF, LDP, VPNv4, eBGP, transfert et trafic. Lire le premier échec avant de poursuivre. |
| `python3 scripts/traffic.py` | Les quatre trajets autorisés doivent fonctionner avant les huit contrôles croisés. |

### Lire le résultat des pings

Chaque case donne le nombre de réponses sur trois essais en utilisant eth1. La diagonale correspond à l’hôte lui-même.

| Source vers destination | A Paris | A Avignon | B Paris | B Bordeaux |
|---|---:|---:|---:|---:|
| A Paris | — | 3 | 0 | 0 |
| A Avignon | 3 | — | 0 | 0 |
| B Paris | 0 | 0 | — | 3 |
| B Bordeaux | 0 | 0 | 3 | — |

Avant le service, les douze trajets échouaient car les CE connaissaient seulement leurs réseaux connectés. Maintenant, les routes autorisées fonctionnent et les LAN de l’autre filiale restent absents des VRF. Les huit absences de réponse prennent donc un sens. Le script exige aussi que le ping ait réellement émis trois paquets. Une panne Docker fait échouer le contrôle.

### Suivre un paquet de Paris à Avignon

1. Sur `host-a-par`, `ip route get 10.10.20.10` doit indiquer 10.10.10.1 sur eth1.
2. Sur `ce-a-par`, `show ip route 10.10.20.0/24` indique le voisin eBGP 172.16.0.1.
3. Sur `pe-par`, comparer `show ip route vrf TENANT_1` et `show ip route vrf TENANT_2`. Seule la première table contient 10.10.20.0/24. Lire les deux chemins LDP et le label VPN.
4. Sur P1, `show bgp vpn-ipv4 detail` explique l’origine des routes. Le trafic peut emprunter P1 ou P2 indépendamment du rôle de réflecteur.
5. Sur `pe-avi`, `show mpls route` montre l’association du label VPN à TENANT_1. La table de cette VRF envoie le paquet vers le CE d’Avignon.
