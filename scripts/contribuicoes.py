"""Gera assets/contribuicoes.svg a partir do calendário público do GitHub."""
import datetime as dt
import pathlib
import re
import sys
import urllib.request

USUARIO = "marksaraujo"
CORES = ["#8b949e33", "#0a3a6b", "#0a66c2", "#2f81f7", "#79c0ff"]
MESES = "Jan Fev Mar Abr Mai Jun Jul Ago Set Out Nov Dez".split()


def ler(html):
    dias = {}
    for celula in re.findall(r"<td[^>]*data-date=[^>]*>", html):
        data = re.search(r'data-date="([\d-]+)"', celula)[1]
        nivel = re.search(r'data-level="(\d)"', celula)[1]
        dias[dt.date.fromisoformat(data)] = int(nivel)
    total = re.search(r"([\d,.]+)\s+contributions?\s+in\s+the\s+last\s+year", html)
    # melhor falhar do que publicar um gráfico vazio
    if len(dias) < 300 or not total:
        sys.exit("calendário não reconhecido; gráfico mantido como estava")
    return dias, int(re.sub(r"\D", "", total[1]))


def desenhar(dias, total):
    inicio = min(dias)
    inicio -= dt.timedelta(days=inicio.isoweekday() % 7)  # domingo
    semanas = (max(dias) - inicio).days // 7 + 1
    largura = 36 + semanas * 13
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="136" viewBox="0 0 {largura} 136" '
        'font-family="Arial,sans-serif" font-size="10" fill="#8b949e">',
        f"<title>{total} contribuições no último ano</title>",
    ]
    for linha, nome in ((1, "Seg"), (3, "Qua"), (5, "Sex")):
        partes.append(f'<text x="4" y="{29 + linha * 13}">{nome}</text>')
    ultima_coluna = -9
    for data, nivel in sorted(dias.items()):
        coluna, linha = (data - inicio).days // 7, data.isoweekday() % 7
        if data.day == 1 and coluna - ultima_coluna > 2:
            partes.append(f'<text x="{32 + coluna * 13}" y="12">{MESES[data.month - 1]}</text>')
            ultima_coluna = coluna
        partes.append(f'<rect x="{32 + coluna * 13}" y="{20 + linha * 13}" width="10" height="10" rx="2" fill="{CORES[nivel]}"/>')
    partes.append(f'<text x="32" y="128">{total} contribuições no último ano</text></svg>')
    return "\n".join(partes) + "\n"


if __name__ == "__main__":
    pedido = urllib.request.Request(f"https://github.com/users/{USUARIO}/contributions", headers={"User-Agent": "generic-client"})
    html = urllib.request.urlopen(pedido, timeout=60).read().decode()
    destino = pathlib.Path(__file__).resolve().parent.parent / "assets" / "contribuicoes.svg"
    destino.write_text(desenhar(*ler(html)), encoding="utf-8", newline="\n")
