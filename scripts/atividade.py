"""Atualiza a seção de atividade recente do README com os últimos pull requests."""

import json
import os
import re
import urllib.request
from pathlib import Path

USUARIA = os.environ.get("USUARIA", "Isabel828")
QUANTIDADE = 6
README = Path(__file__).resolve().parent.parent / "README.md"
INICIO, FIM = "<!-- ATIVIDADE:INICIO -->", "<!-- ATIVIDADE:FIM -->"


def buscar_prs() -> list[dict]:
    url = (f"https://api.github.com/search/issues?q=author:{USUARIA}+type:pr+is:public"
           f"&sort=updated&order=desc&per_page={QUANTIDADE}")
    pedido = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if os.environ.get("GITHUB_TOKEN"):
        pedido.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(pedido, timeout=30) as resposta:
        return json.load(resposta)["items"]


def situacao(pr: dict) -> str:
    if pr.get("pull_request", {}).get("merged_at"):
        return "Mesclado"
    return "Aberto" if pr["state"] == "open" else "Fechado"


def montar_tabela(prs: list[dict]) -> str:
    linhas = ["| Pull request | Descrição | Situação |", "|---|---|---|"]
    for pr in prs:
        repositorio = pr["repository_url"].rsplit("/", 1)[-1]
        titulo = pr["title"].replace("|", "/")
        linhas.append(f"| [{repositorio}#{pr['number']}]({pr['html_url']}) | {titulo} | {situacao(pr)} |")
    return "\n".join(linhas)


def main() -> None:
    texto = README.read_text(encoding="utf-8")
    novo = re.sub(f"{INICIO}.*?{FIM}", f"{INICIO}\n{montar_tabela(buscar_prs())}\n{FIM}", texto, flags=re.S)
    if novo != texto:
        README.write_text(novo, encoding="utf-8")
        print("README atualizado")
    else:
        print("Nada mudou")


if __name__ == "__main__":
    main()
