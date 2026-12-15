# Reseau-NetOps

**PoC MPLS L3VPN sur Arista cEOS** — La filiale A relie Paris à Avignon et la
filiale B relie Paris à Bordeaux. Les quatre trajets au sein des filiales
fonctionnent. Les huit trajets croisés restent sans réponse et les tables
des VRF ne contiennent aucun LAN de l’autre filiale.

**Reconstruction vérifiée en 8 min 38 s pour les deux intranets ensemble**,
sauvegarde, suppression, déploiement et tests compris, images déjà présentes sur LAB.

Commencer par le [suivi J1 et J2](docs/suivi-j1-j2.md) pour comprendre le
chemin d’un paquet, puis suivre la [procédure de reconstruction](docs/reconstruction.md)
pour reproduire le service. Le [journal du socle](docs/journal-2026-11-06.md)
conserve les 91 premiers contrôles IP et OSPF.

**Pour rejoindre le laboratoire depuis un nouveau PC :** suivre le
[guide guidé du groupe pour Containerlab et VS Code](docs/vscode-containerlab.md).

La [documentation complète du projet](docs/documentation-projet.md) retrace
le travail depuis le 5 novembre : conception, environnement, déploiement,
configurations, tests, accès VS Code, Git et étapes restantes.

L'architecture retenue comprend **13 équipements** : quatre hosts, quatre CE,
trois PE et deux P. **PE-PAR est partagé par les deux filiales**.

`toolsG2` (`10.108.2.29/24`) accueille la copie Git et la documentation.
`labG2` (`10.108.2.65/24`) héberge Containerlab, les 13 conteneurs, les tests
et le premier contrôleur Ansible. L'accès routé de TOOLS au management des
conteneurs reste une étape ultérieure.

## Fichiers du projet

| Élément | Étapes concernées | État |
|---|---|---|
| [Documentation complète](docs/documentation-projet.md) | Ensemble du projet | Historique et état des réalisations |
| [Topologie Containerlab](topology.yml) | Déploiement | 13 nœuds et 15 liens |
| [Variables et adressage](data/fabric.yml) | Conception | Source des artefacts générés |
| [Câblage](docs/cablage.md) | Contrôle | Interfaces et IP des 15 liens |
| [Procédure LAB](docs/deploiement.md) | Exécution | Commandes et résultats attendus |
| [Journal du jour](docs/journal-2026-11-06.md) | Preuves | Résultats réellement recueillis |
| [Environnement des deux VM](docs/environnement-vm.md) | Infrastructure | État fourni et contrôles SSH |
| [Guide du groupe : Containerlab et VS Code](docs/vscode-containerlab.md) | Accès et utilisation | Installation du client, VPN, SSH, premiers tests et dépannage |
| [Inventaire de référence](inventory/hosts.yml) | Adressage | Deux VM et 13 équipements |
| [Playbooks](playbooks/) | Provisionnement | Inventaire Containerlab, eAPI HTTPS et contrôle du service |
| [Gabarits Jinja2](templates/) | Configuration | Base, OSPF, LDP, VPNv4, VRF et eBGP |
| [Feuille de route](docs/feuille-de-route.md) | Projet complet | Conception L3VPN et étapes futures |

## Exécution sur LAB

Depuis le terminal Linux de LAB, pour consulter un laboratoire existant
sans interrompre le groupe, lancer les commandes suivantes.

```sh
cd ~/Reseau-NetOps
export PATH="$HOME/.local/bin:$PATH"
python3 scripts/prepare.py --check
ansible-inventory --graph
ansible-playbook playbooks/checkup.yml
```

Pour provisionner une instance absente, utiliser `bash scripts/rebuild.sh`.
Sur une instance déjà amorcée, `ansible-playbook playbooks/site.yml` applique
le service. Le contrôle `checkup.yml` s’arrête à la première couche défaillante.
Le mode de reconstruction avec suppression est réservé aux essais coordonnés
du groupe. Les scripts historiques d’activation OSPF restent disponibles
pour comprendre la première phase.

Modifier `data/fabric.yml`, puis lancer `python3 scripts/prepare.py` pour
régénérer les fichiers. Un rendu ne modifie pas les routeurs en fonctionnement.
Les sorties brutes sont dans `reports/`, ignoré par Git ; versionner un bilan
sans secrets dans `docs/`. Les mots de passe et images cEOS restent hors du dépôt.

Les VM utilisent DHCP. Ansible cible les équipements depuis LAB grâce à
`clab-netops/ansible-inventory.yml`, régénéré à chaque déploiement.
Les sauvegardes, l’inventaire généré et les secrets restent hors de Git.
La supervision gNMI, gNMIc, Prometheus et Grafana reste à réaliser.
