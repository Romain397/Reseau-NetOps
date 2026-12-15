"""Initialisation locale uniquement. Après cette étape, le réseau passe par eAPI."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import secrets
import subprocess as sp
import time
import yaml
from prepare import ROOT, load_model, validate

LAB = ROOT / 'clab-netops'
KEY = Path.home() / '.config/netops/eapi'


def configure(item):
    name, node = item
    address = node['management']
    cert = LAB / name / 'ssl'
    (cert / 'node.key').chmod(0o600)
    sp.run(['openssl', 'verify', '-CAfile', cert/'ca.crt', '-verify_ip', address,
            cert/'node.crt'], check=True, stdout=sp.DEVNULL)
    prefix = ['docker', 'exec', '-i', 'clab-netops-'+name, 'Cli', '-p', '15']
    deadline = time.monotonic() + 300
    while time.monotonic() < deadline:
        status = sp.run(prefix + ['-c', 'show hostname'], text=True, capture_output=True)
        if 'Hostname: ' + name in status.stdout:
            break
        time.sleep(3)
    else:
        raise RuntimeError(f'{name} indisponible')
    # Le mot de passe et son empreinte ne passent ni dans argv ni dans les journaux.
    digest = sp.check_output(['openssl', 'passwd', '-6', '-stdin'],
                             input=KEY.read_bytes()).decode().strip()
    commands = f"""enable
configure terminal
username netopsapi privilege 15 role network-admin secret sha512 {digest}
management security
   ssl profile NETOPS
      certificate node.crt key node.key
   exit
exit
management api http-commands
   protocol https ssl profile NETOPS
   no protocol http
   no shutdown
   vrf MGMT
      no shutdown
end
write memory
"""
    result = sp.run(prefix, input=commands, capture_output=True, text=True, timeout=90)
    if result.returncode or '%' in result.stdout or '%' in result.stderr:
        raise RuntimeError(f'{name} erreur lors de l’amorçage eAPI')
    print(name, 'eAPI configurée sur MGMT', flush=True)


def main():
    os.umask(0o077)
    model = load_model()
    validate(*model)
    _, routers, hosts, _ = model
    groups = yaml.safe_load((LAB/'ansible-inventory.yml').read_text())['all']['children']
    for group, nodes in [('arista_ceos', routers), ('linux', hosts)]:
        actual = {k: v['ansible_host'] for k, v in groups[group]['hosts'].items()}
        if actual != {'clab-netops-'+n: v['management'] for n,v in nodes.items()}:
            raise SystemExit('Inventaire Containerlab incohérent pour '+group)
    KEY.parent.mkdir(parents=True, exist_ok=True)
    if not KEY.exists():
        with KEY.open('x') as out:
            out.write(secrets.token_hex(32)+'\n')
    if KEY.stat().st_mode & 0o077 or len(KEY.read_text().strip()) < 32:
        raise SystemExit('Vérifier la longueur du secret et ses droits (0600)')
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(configure, routers.items()))


if __name__ == '__main__':
    main()
