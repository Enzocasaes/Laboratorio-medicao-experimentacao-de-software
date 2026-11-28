"""Gera a lista de dominios de C3 da coleta definitiva (pendencia L1).

Segue a regra pre-registrada (PlanejamentoEPesquisa 9.7; Protocolo R7 e 8.2):

1. **Fonte congelada.** Uma lista Tranco identificada pelo seu ID permanente,
   versionada em `Sprint02/dominios/` (comprimida) com o SHA-256 do CSV.
2. **Tres estratos de 60** (D3), disjuntos:

   | Estrato | Conjunto de onde se sorteia |
   | --- | --- |
   | `global` | posicoes 1 a 1.000, sem `.br` |
   | `brasil` | os 500 primeiros dominios `.br`, pela ordem do ranking |
   | `cauda`  | posicoes 100.001 a 1.000.000, sem os do estrato `brasil` |

3. **Primeira linha reservada ao E-2 sem zona** (R7): `wikipedia.org`, do
   topo global e sem relacao com Cloudflare ou Google. Escolhida a mao, nao
   sorteada; conta como um dos 60 do estrato global.
4. **Sorteio com semente registrada.** Cada estrato e' embaralhado pela
   semente; os candidatos sao qualificados nessa ordem ate' completar 60.
5. **Qualificacao previa.** Sai o dominio que nao devolve NOERROR com ao
   menos um registro A **nos dois** resolvedores publicos, em Do53 (o tipo de
   consulta do E-1). O padrao de cada rede nao entra aqui porque muda de rede
   para rede; ele e' exercitado na rodada de teste (Protocolo 6.4).
   Cada consulta de qualificacao respeita a cadencia R8 (1/s por servico).

Sai `Sprint02/dominios/c3.txt` (o `--dominios` do coletor) e
`Sprint02/dominios/qualificacao.csv`, com cada candidato testado, a ordem do
sorteio e o resultado — e' o rastro auditavel de por que cada nome entrou ou
saiu. O sorteio e' reprodutivel; a qualificacao depende do DNS no dia, e por
isso o resultado dela fica gravado em vez de recalculado.

Uso (a partir de Lab5/, com a .venv da coleta):

    python Sprint02/gerar_lista_c3.py --tranco Sprint02/dominios/tranco_947L2.csv.gz
    python Sprint02/gerar_lista_c3.py --tranco ... --sem-rede   # so' o sorteio
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

LAB5 = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB5 / "Sprint01" / "coleta"))

PASTA = LAB5 / "Sprint02" / "dominios"
TRANCO_ID = "947L2"
SEMENTE = 20261128
POR_ESTRATO = 60
NOME_E2 = "wikipedia.org"          # R7
GLOBAL_ATE = 1_000
BRASIL_PRIMEIROS = 500
CAUDA_DE, CAUDA_ATE = 100_001, 1_000_000


def ler_tranco(caminho: Path) -> tuple[list[tuple[int, str]], str]:
    """(posicao, dominio) da lista e o SHA-256 do CSV descomprimido."""
    bruto = caminho.read_bytes()
    if caminho.suffix == ".gz":
        bruto = gzip.decompress(bruto)
    linhas = []
    for linha in csv.reader(io.StringIO(bruto.decode("utf-8"))):
        if len(linha) == 2:
            linhas.append((int(linha[0]), linha[1].strip().lower()))
    return linhas, hashlib.sha256(bruto).hexdigest()


def estratos(tranco: list[tuple[int, str]]) -> dict[str, list[str]]:
    """Os tres conjuntos de onde se sorteia, disjuntos e em ordem de ranking."""
    br = [d for _, d in tranco if d.endswith(".br")][:BRASIL_PRIMEIROS]
    em_br = set(br)
    glob = [d for p, d in tranco if p <= GLOBAL_ATE and not d.endswith(".br")
            and d != NOME_E2]
    cauda = [d for p, d in tranco if CAUDA_DE <= p <= CAUDA_ATE and d not in em_br]
    return {"global": glob, "brasil": br, "cauda": cauda}


def ordem_de_sorteio(conjuntos: dict[str, list[str]], semente: int) -> dict[str, list[str]]:
    """Cada estrato embaralhado pela semente, na ordem global, brasil, cauda."""
    sorteio = random.Random(semente)
    saida = {}
    for estrato in ("global", "brasil", "cauda"):
        candidatos = list(conjuntos[estrato])
        sorteio.shuffle(candidatos)
        saida[estrato] = candidatos
    return saida


def qualificar_com_rede():
    """Qualificador real: NOERROR com registro A no 1.1.1.1 e no 8.8.8.8."""
    import coletor as col
    import medidor as md

    cadencia = col.Cadencia({r.id for r in md.PUBLICOS})

    def qualificar(dominio: str) -> dict:
        resultado = {}
        for resolvedor in md.PUBLICOS:
            m = cadencia.consultar(resolvedor.id, md.medir_do53, resolvedor, dominio)
            resultado[resolvedor.id] = (m.rcode or m.erro, m.ttl is not None)
        aprovado = all(rc == "NOERROR" and tem_a for rc, tem_a in resultado.values())
        def texto(rc: str, tem_a: bool) -> str:
            return rc if tem_a or rc != "NOERROR" else "NOERROR sem A"
        return {"aprovado": aprovado,
                "cf": texto(*resultado["1.1.1.1"]),
                "gg": texto(*resultado["8.8.8.8"])}
    return qualificar


def montar(ordem: dict[str, list[str]], qualificar, por_estrato: int = POR_ESTRATO,
           registrar=lambda *_: None) -> tuple[list[tuple[str, str]], list[dict]]:
    """Percorre cada estrato na ordem sorteada ate' `por_estrato` aprovados."""
    escolhidos: list[tuple[str, str]] = []
    rastro: list[dict] = []
    primeiro = qualificar(NOME_E2)
    rastro.append({"estrato": "global", "ordem_sorteio": 0, "dominio": NOME_E2,
                   **primeiro, "entrou": primeiro["aprovado"],
                   "motivo": "R7: primeira linha, escolhida a mao"})
    if not primeiro["aprovado"]:
        raise SystemExit(f"{NOME_E2} nao passou na qualificacao: R7 precisa de outro nome")
    escolhidos.append((NOME_E2, "global"))
    for estrato in ("global", "brasil", "cauda"):
        meta = por_estrato - (1 if estrato == "global" else 0)
        aprovados = 0
        for posicao, dominio in enumerate(ordem[estrato], start=1):
            if aprovados == meta:
                break
            q = qualificar(dominio)
            entrou = q["aprovado"]
            aprovados += entrou
            if entrou:
                escolhidos.append((dominio, estrato))
            rastro.append({"estrato": estrato, "ordem_sorteio": posicao, "dominio": dominio,
                           **q, "entrou": entrou,
                           "motivo": "" if entrou else "sem NOERROR com registro A nos dois"})
            registrar(estrato, aprovados, meta, dominio, entrou)
        if aprovados < meta:
            raise SystemExit(f"estrato {estrato}: so' {aprovados} de {meta} qualificados")
    return escolhidos, rastro


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--tranco", type=Path, required=True,
                   help=f"CSV (ou .csv.gz) da lista Tranco {TRANCO_ID}")
    p.add_argument("--semente", type=int, default=SEMENTE)
    p.add_argument("--saida", type=Path, default=PASTA)
    p.add_argument("--sem-rede", action="store_true",
                   help="aprova todos sem consultar (so' para conferir o sorteio)")
    a = p.parse_args()

    tranco, sha = ler_tranco(a.tranco)
    ordem = ordem_de_sorteio(estratos(tranco), a.semente)
    if a.sem_rede:
        qualificar = lambda d: {"aprovado": True, "cf": "-", "gg": "-"}  # noqa: E731
    else:
        qualificar = qualificar_com_rede()

    def progresso(estrato, feitos, meta, dominio, entrou):
        print(f"{estrato:7s} {feitos:2d}/{meta} {'+' if entrou else '-'} {dominio}",
              file=sys.stderr, flush=True)

    escolhidos, rastro = montar(ordem, qualificar, registrar=progresso)

    a.saida.mkdir(parents=True, exist_ok=True)
    agora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cabecalho = [
        "# Lab05 - lista de C3 da coleta definitiva (pendencia L1).",
        "# Gerada por `python Sprint02/gerar_lista_c3.py`. Nao editar a mao.",
        f"# Fonte: Tranco {TRANCO_ID} (https://tranco-list.eu/list/{TRANCO_ID}), "
        f"SHA-256 do CSV {sha}",
        f"# Semente {a.semente}; {POR_ESTRATO} por estrato; qualificacao em {agora}"
        + (" (SEM REDE: nao usar na coleta)" if a.sem_rede else ""),
        f"# Primeira linha = nome do E-2 sem zona (Protocolo R7).",
        "# Formato: dominio estrato",
    ]
    (a.saida / "c3.txt").write_text(
        "\n".join(cabecalho + [f"{d} {e}" for d, e in escolhidos]) + "\n",
        encoding="utf-8", newline="\n")
    with open(a.saida / "qualificacao.csv", "w", encoding="utf-8", newline="") as arq:
        campos = ["estrato", "ordem_sorteio", "dominio", "cf", "gg", "aprovado",
                  "entrou", "motivo"]
        escritor = csv.DictWriter(arq, fieldnames=campos, lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(rastro)
    contagem = {e: sum(1 for _, x in escolhidos if x == e) for e in ("global", "brasil", "cauda")}
    print(f"{len(escolhidos)} dominios {contagem}; {len(rastro)} candidatos testados; "
          f"gravado em {a.saida}")


if __name__ == "__main__":
    main()
