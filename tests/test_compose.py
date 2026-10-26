"""Exposition réseau de docker-compose.yml : rien n'écoute hors de cette machine, le tunnel ne démarre que sur demande."""
import re
from pathlib import Path

COMPOSE = (Path(__file__).resolve().parent.parent / "docker-compose.yml").read_text(encoding="utf-8")


def _service(nom):
    bloc = re.search(rf"^  {re.escape(nom)}:\n(.*?)(?=^  \S|^\S|\Z)", COMPOSE, re.S | re.M)
    assert bloc, nom
    return bloc.group(1)


def test_ports_publies_sur_cette_machine_seulement():
    for port in re.findall(r'^\s+- "([^"]+:\d+)"', COMPOSE, re.M):
        assert port.startswith("127.0.0.1:"), port


def test_tunnel_seulement_sur_demande():
    tunnel = _service("tunnel")
    assert "profiles: [tunnel]" in tunnel
    assert "ports:" not in tunnel
    # Jeton dans .env, jamais dans le dépôt. « :? » bloquerait docker compose même sans le profil (constaté le 27/10).
    assert "TUNNEL_TOKEN: ${CLOUDFLARE_TUNNEL_TOKEN:-}" in tunnel
    assert re.search(r"image: cloudflare/cloudflared:\d{4}\.\d+\.\d+", tunnel)  # version figée


def test_historique_des_executions_purge_apres_7_jours():
    """L'historique de n8n garde les réponses de Dropcontact et de Claude : minimisation (cahier, section 6)."""
    assert 'EXECUTIONS_DATA_PRUNE: "true"' in COMPOSE
    assert 'EXECUTIONS_DATA_MAX_AGE: "168"' in COMPOSE


def test_aucun_jeton_en_clair():
    assert not re.search(r"eyJ[A-Za-z0-9_-]{20,}", COMPOSE)
