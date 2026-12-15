"""Tests orientés du service. Une erreur Docker ne vaut jamais un refus réseau."""
from concurrent.futures import ThreadPoolExecutor
from itertools import permutations
import re
import subprocess
from prepare import load_model, validate


def probe(pair):
    a, b = pair
    allow = a['tenant'] == b['tenant']
    host = 'clab-netops-host-' + a['id']
    cmd = ['docker', 'exec', host, 'ping', '-I', 'eth1', '-c', '3', '-i', '0.5',
           '-W', '2', b['host_ip']]
    result = subprocess.run(cmd, text=True, capture_output=True, timeout=15)
    count = re.search(r'3 packets transmitted, (\d+) received', result.stdout)
    expected = (0, 3) if allow else (1, 0)
    actual = result.returncode, int(count[1]) if count else None
    status = 'OK' if expected == actual else 'ECHEC'
    print(f"{status} {a['id']} -> {b['id']} : {actual[1]}/3, attendu {expected[1]}/3",
          flush=True)
    return expected == actual


if __name__ == '__main__':
    model = load_model()
    validate(*model)
    pairs = list(permutations(model[0]['sites'], 2))
    with ThreadPoolExecutor(4) as pool:
        for allow, size in [(True, 4), (False, 8)]:
            group = [(a,b) for a,b in pairs if (a['tenant'] == b['tenant']) == allow]
            if len(group) != size or not all(list(pool.map(probe, group))):
                raise SystemExit('Matrice de trafic non conforme')
