# Reconstruire le laboratoire partagé

Depuis LAB, dans `~/Reseau-NetOps`, prévenir le groupe avant toute interruption.
Pour observer le laboratoire sans le modifier, utiliser `sudo -n containerlab inspect -t topology.yml`.

## J1 — Cycle de base

1. Vérifier la révision Git, les deux images locales et l’espace disque. Exécuter `python3 scripts/prepare.py --check`.
2. Pour retirer le laboratoire complet, exécuter `bash scripts/destroy.sh --confirm-netops`. Le script contrôle le chemin de topologie et les treize membres du réseau. Il archive le répertoire Containerlab, les configurations actives, les annotations éventuelles et la révision dans un dossier privé du compte LAB. Ces fichiers peuvent contenir des secrets. Les conserver hors de Git.
3. Pour recréer les treize nœuds de base, exécuter `bash scripts/deploy.sh`. Le répertoire clab-netops est régénéré. Le dessin personnel reste à côté de topology.yml.
4. Attendre la disponibilité des CLI EOS et lancer `python3 scripts/verify.py`. Les 61 contrôles couvrent les interfaces et le voisinage direct.

En cas d’erreur, lire les journaux dans `reports/` et comparer les nœuds à `topology.yml`. Un réseau incomplet ou contenant un équipement extérieur interrompt le script de suppression avant la destruction. La procédure cible exclusivement netops.
