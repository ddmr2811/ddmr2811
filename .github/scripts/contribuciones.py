"""Contribuciones del último año, semana a semana, con el total que da GitHub.

Solo lee el calendario público del perfil. Le vale el token del propio workflow.
Biblioteca estándar, sin dependencias.
Uso: GITHUB_TOKEN=... python3 contribuciones.py > contribuciones.svg
"""
import datetime
import json
import os
import sys
import urllib.request

USUARIO = "ddmr2811"
MESES = "ene feb mar abr may jun jul ago sep oct nov dic".split()
CONSULTA = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def calendario():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": CONSULTA, "variables": {"u": USUARIO}}).encode(),
        headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "perfil-contribuciones"})
    with urllib.request.urlopen(req, timeout=30) as r:
        datos = json.load(r)
    if datos.get("errors"):
        sys.exit(f"GitHub no da el calendario: {datos['errors'][0].get('message')}")
    return datos["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def main():
    cal = calendario()
    semanas = [(s["contributionDays"][0]["date"], sum(d["contributionCount"] for d in s["contributionDays"]))
               for s in cal["weeks"]]
    total, tope = cal["totalContributions"], max(n for _, n in semanas)
    if not tope:
        sys.exit("No hay contribuciones que contar: no escribo nada.")
    hoy = datetime.date.fromisoformat(cal["weeks"][-1]["contributionDays"][-1]["date"])
    ancho, alto, x0, base, alto_max = 480, 208, 25, 170, 76
    paso = (ancho - 2 * x0) / len(semanas)
    barras, meses, ultimo = [], [], None
    for i, (dia, n) in enumerate(semanas):
        x, h = x0 + i * paso, max(n / tope * alto_max, 2)
        barras.append(f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{paso - 2:.1f}" height="{h:.1f}" rx="1.5"'
                      f' fill="{"#2F6BFF" if n else "#30363d"}"/>')
        mes = int(dia[5:7])
        if mes != ultimo and i + 2 < len(semanas) and (ultimo is not None or int(dia[8:]) <= 7):
            meses.append(f'<text x="{x:.1f}" y="{base + 18}" class="s">{MESES[mes - 1]}</text>')
        ultimo = mes
    cifra = f"{total:,}".replace(",", ".")
    print(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{ancho}" height="{alto}" viewBox="0 0 {ancho} {alto}" role="img" aria-label="{cifra} contribuciones en el último año">
<style>.t{{font:600 16px -apple-system,Segoe UI,Helvetica,Arial,sans-serif;fill:#2F6BFF}}.s{{font:12px -apple-system,Segoe UI,Helvetica,Arial,sans-serif;fill:#8b949e}}.n{{font:600 28px -apple-system,Segoe UI,Helvetica,Arial,sans-serif;fill:#e6edf3}}</style>
<rect x="0.5" y="0.5" width="{ancho - 1}" height="{alto - 1}" rx="8" fill="#0d1117" stroke="#30363d"/>
<text x="{x0}" y="32" class="t">Contribuciones</text>
<text x="{ancho - x0}" y="32" class="s" text-anchor="end">último año, hasta el {hoy.day} {MESES[hoy.month - 1]} {hoy.year}</text>
<text x="{x0}" y="70" class="n">{cifra}</text>
{"".join(barras)}
{"".join(meses)}
</svg>''')


if __name__ == "__main__":
    main()
