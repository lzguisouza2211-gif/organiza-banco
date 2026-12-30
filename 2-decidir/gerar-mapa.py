"""Gera um mapa visual do banco, com a visão de hoje e a de depois. Não se conecta a banco nenhum.

Uso: python3 2-decidir/gerar-mapa.py [pasta]     (padrão: saida)
Lê estrutura.json e plano.json da pasta e escreve mapa.html nela. Sem plano.json, mostra só como está hoje.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ACOES = {"manter", "corrigir", "juntar", "enxugar", "decidir"}


def montar(linhas, plano):
    destino = plano.get("tabelas", {})
    colunas, relacoes = defaultdict(list), defaultdict(dict)
    for r in linhas:
        if r["secao"] == "2-COLUNA":
            colunas[r["tabela"]].append((r["item"].split(" ", 1)[1], r["detalhe"]))
        elif r["secao"] == "3-RELACAO":
            de, para = r["detalhe"].split(" -> ", 1)
            for c in de.split(","):
                relacoes[r["tabela"]][c.strip()] = re.sub(r" \(.*", "", para)
    saida = []
    for r in linhas:
        if r["secao"] == "1-TABELA":
            t = r["tabela"]
            p = destino.get(t, {})
            saida.append({
                "t": t, "l": int(r["detalhe"]), "a": p.get("area", "Sem área"), "g": p.get("acao", "manter"),
                "d": p.get("nova", t), "m": p.get("motivo", ""),
                "c": [[n, tipo, relacoes[t].get(n, "")] for n, tipo in colunas[t]],
            })
    return saida


def conferir(linhas, plano):
    existe = {r["tabela"] for r in linhas if r["secao"] == "1-TABELA"}
    destino = plano.get("tabelas", {})
    avisos = [f"Falta no plano: {t}" for t in sorted(existe - set(destino))]
    avisos += [f"Está no plano, mas não no banco: {t}" for t in sorted(set(destino) - existe)]
    avisos += [f"Ação desconhecida em {t}: {p.get('acao')}" for t, p in destino.items() if p.get("acao") not in ACOES]
    return avisos


def main():
    pasta = Path(sys.argv[1] if len(sys.argv) > 1 else "saida")
    if not (pasta / "estrutura.json").exists():
        sys.exit(f"Não achei {pasta / 'estrutura.json'}. Rode antes o raio-x-banco.sql.")
    linhas = json.loads((pasta / "estrutura.json").read_text(encoding="utf-8-sig"))
    arquivo = pasta / "plano.json"
    plano = json.loads(arquivo.read_text(encoding="utf-8-sig")) if arquivo.exists() else {}
    if plano:
        for aviso in conferir(linhas, plano):
            print("AVISO:", aviso)
    dados = {
        "titulo": plano.get("titulo", "Mapa do banco"), "resumo": plano.get("resumo", ""), "plano": bool(plano),
        "tabelas": montar(linhas, plano), "novas": plano.get("novas", []), "problemas": plano.get("problemas", []),
    }
    modelo = (Path(__file__).parent / "modelo-mapa.html").read_text(encoding="utf-8")
    texto = json.dumps(dados, ensure_ascii=False).replace("<", "\\u003c")
    (pasta / "mapa.html").write_text(modelo.replace("/*DADOS*/null", texto), encoding="utf-8")
    print(f"Pronto: {pasta / 'mapa.html'}. Abra no navegador.")


if __name__ == "__main__":
    main()
