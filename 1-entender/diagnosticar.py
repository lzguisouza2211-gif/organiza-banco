"""Lê o JSON do raio-x e escreve saida/diagnostico.md. Não se conecta a banco nenhum.

Uso: python 1-entender/diagnosticar.py saida/estrutura.json
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

PARECE_ID = re.compile(r"(^id_|_id$|id$|_by$|_por$|criadopor$|atualizadopor$)", re.I)
PARECE_VALOR = re.compile(r"valor|preco|juros|multa|total|amount|price", re.I)
PARECE_DATA = re.compile(r"^data|_data$|expira|_em$|_at$|date", re.I)
PARECE_SEGREDO = re.compile(r"senha|password|token|secret", re.I)
GRANDE = 40


def ler(caminho):
    linhas = json.loads(Path(caminho).read_text(encoding="utf-8-sig"))
    tabelas, colunas, relacoes, indices, objetos = {}, defaultdict(list), defaultdict(list), defaultdict(list), []
    for r in linhas:
        secao, tabela, item, detalhe = r["secao"], r["tabela"], r["item"], r["detalhe"]
        if secao == "1-TABELA":
            tabelas[tabela] = int(detalhe)
        elif secao == "2-COLUNA":
            colunas[tabela].append((item.split(" ", 1)[1], detalhe))
        elif secao == "3-RELACAO":
            relacoes[tabela].append([c.strip().lower() for c in detalhe.split(" -> ")[0].split(",")])
        elif secao == "4-INDICE":
            m = re.match(r"(PK |UNICO )?\((.*)\)", detalhe)
            indices[tabela].append((item, (m[1] or "").strip(), [c.strip().lower() for c in m[2].split(",")]))
        elif secao == "5-OBJETO":
            objetos.append((tabela, item))
    return tabelas, colunas, relacoes, indices, objetos


def diagnosticar(tabelas, colunas, relacoes, indices, objetos):
    a = defaultdict(list)
    for t in tabelas:
        pk = next((cols for _, tipo, cols in indices[t] if tipo == "PK"), [])
        com_relacao = {c for cols in relacoes[t] for c in cols}
        if not pk:
            a["Tabelas sem chave primária"].append(t)
        if len(colunas[t]) >= GRANDE:
            a[f"Tabelas com {GRANDE} colunas ou mais"].append(f"{t} ({len(colunas[t])})")
        if tabelas[t] == 0:
            a["Tabelas vazias neste ambiente"].append(t)
        for nome, tipo in colunas[t]:
            onde, texto = f"{t}.{nome}", "char" in tipo
            if texto and PARECE_VALOR.search(nome):
                a["Possível dinheiro como texto"].append(onde)
            elif texto and PARECE_DATA.search(nome):
                a["Possível data como texto"].append(onde)
            if tipo.startswith(("int", "bigint", "uniqueidentifier")) and PARECE_ID.search(nome) \
                    and nome.lower() not in com_relacao and nome.lower() not in pk:
                a["Parece apontar para outra tabela, sem relação criada"].append(onde)
            if "varbinary(max)" in tipo:
                a["Arquivo dentro do banco"].append(onde)
            if texto and PARECE_SEGREDO.search(nome) and "hash" not in nome.lower():
                a["Senha ou token: conferir se é gravado com hash"].append(onde)
        for nome, tipo, cols in indices[t]:
            if not tipo and cols == pk:
                a["Índice que repete a chave primária"].append(f"{t}.{nome}")
        for cols in relacoes[t]:
            if not any(ix[: len(cols)] == cols for _, _, ix in indices[t]):
                a["Relação sem índice"].append(f"{t}.{', '.join(cols)}")
    a["Regras dentro do banco, a reescrever se migrar"] = [f"{n} ({tipo})" for n, tipo in objetos]
    return {titulo: itens for titulo, itens in a.items() if itens}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    dados = ler(sys.argv[1])
    achados = diagnosticar(*dados)
    texto = [
        "# Diagnóstico", "",
        f"{len(dados[0])} tabelas, {sum(map(len, dados[1].values()))} colunas, {sum(map(len, dados[2].values()))} relações.", "",
        "As regras olham só nomes e tipos. Trate cada item como suspeita e confirme no código.",
    ]
    for titulo, itens in achados.items():
        texto += ["", f"## {titulo} ({len(itens)})", ""] + [f"- `{i}`" for i in itens]
    saida = Path("saida")
    saida.mkdir(exist_ok=True)
    (saida / "diagnostico.md").write_text("\n".join(texto) + "\n", encoding="utf-8")
    print("Pronto: saida/diagnostico.md")
    for titulo, itens in achados.items():
        print(f"{len(itens):4}  {titulo}")


if __name__ == "__main__":
    main()
