# Lab05 — Dados e evidências da execução experimental

**Issue 04 · Participante B · 28/11/2026**

Este documento identifica a base de dados definitiva da S02, lista os arquivos,
scripts e registros que a produziram e mostra como cada número do
[relatório final](RelatorioFinal.md) volta até a linha do CSV bruto que o
originou. Para executar os passos, ver [`Reproducao.md`](Reproducao.md).

---

## 1. A base de dados definitiva

| Item | Valor |
| --- | --- |
| **Base que a análise lê** | [`Sprint02/base_validada/consultas.csv.gz`](../Sprint02/base_validada/README.md), filtrada por `lote == "provisoria"` |
| Origem | coleta da `rede-c` de 24/11/2026, 14:15–14:25 (UTC−3) |
| Consultas | **1.500** (900 no E-1, 600 no E-2), 60 rodadas, 0 falhas, 0 exclusões, 75 latências discrepantes sinalizadas e mantidas |
| Decisão que a torna definitiva | **D13** (24/11/2026), ratificada pela **D14** (28/11/2026) ([Protocolo, 8.1](ProtocoloExperimental.md)) |
| Por que o lote se chama `provisoria` | o nome faz parte do caminho do bruto, que entra no manifesto com SHA-256; renomear quebraria a verificação de integridade ([`base/README.md`](../Sprint02/base/README.md), seção 1) |

**Atenção ao filtrar.** A base tem 1.780 consultas: 1.500 do lote
`provisoria` (S02) e 280 do lote `piloto` (S01). Toda contagem da S02 filtra
`lote == "provisoria"`, como fazem os scripts de análise. O lote `definitiva`
está **vazio**: a coleta de 7 dias foi iniciada em 28/11/2026 às 17:12 e
interrompida depois de 1 rodada. Essa rodada foi descartada, não foi
consolidada e não está no repositório.

## 2. Fluxo dos dados

```text
coletor.py (rede-c, 24/11/2026)
   │  grava, sem edição posterior
   ▼
Sprint02/dados/provisoria/        BRUTO      rede-c.csv · rede-c.log · rede-c_ficha_20261124.json
   │  consolidar_base.py          manifesto com SHA-256 de cada bruto; recusa bruto fora do esquema
   ▼
Sprint02/base/                    GERADO     consultas.csv.gz (34 colunas) · rodadas · execucoes · fichas
   │  validar_base.py             ausentes, duplicatas, tipos, valores; exclusões e sinalizações
   ▼
Sprint02/base_validada/           GERADO     consultas.csv.gz (+ sinalizacoes) · exclusoes · ocorrencias
   │  analise.py · inferencia.py · descritiva.py · conformidade.py · graficos.py
   ▼
Sprint02/resultados/              GERADO     .md, .json e .svg conferidos pela CI a cada push
   │  interpretação (texto escrito)
   ▼
resultados/README.md · Docs/AmeacasAValidade.md · Docs/Conclusoes.md · Docs/RelatorioFinal.md
```

Cada camada só **lê** a anterior. Nada a montante é reescrito.

## 3. Inventário dos arquivos

### 3.1 Dados brutos (lote `provisoria`)

Os SHA-256 vêm do manifesto [`Sprint02/base/arquivos_brutos.csv`](../Sprint02/base/arquivos_brutos.csv),
que a CI confere a cada push (`consolidar_base.py --verificar`).

| Arquivo | Conteúdo | Linhas | SHA-256 (manifesto) |
| --- | --- | --- | --- |
| [`rede-c.csv`](../Sprint02/dados/provisoria/rede-c.csv) | uma linha por consulta, 30 colunas | 1.501 (cabeçalho + 1.500) | `cbeae43f…18ec870` |
| [`rede-c.log`](../Sprint02/dados/provisoria/rede-c.log) | saída de erros do coletor: parâmetros, ficha do início, versões, semente, rodadas, avisos, fim | 85 | `537665eb…c1a3917` |
| [`rede-c_ficha_20261124.json`](../Sprint02/dados/provisoria/rede-c_ficha_20261124.json) | ficha da rede refeita às 14:28: classificação (b), upstream do padrão, interceptação | 48 | `fd0b4fc2…bfdf01` |
| [`README.md`](../Sprint02/dados/provisoria/README.md) | desvios do protocolo, endereço do padrão, linha do tempo da ficha, alcance | — | (texto) |

O lote `piloto` da S01 (`Sprint01/dados/piloto_c.csv` e `rede_piloto-c.json`)
também está na base, mas não entra em nenhum resultado da S02.

### 3.2 Bases geradas

| Pasta | Arquivos | O que tem | Gerado por |
| --- | --- | --- | --- |
| [`Sprint02/base/`](../Sprint02/base/README.md) | `consultas.csv.gz`, `rodadas.csv`, `execucoes.csv`, `fichas.csv`, `arquivos_brutos.csv` | cópia fiel do bruto, todos os lotes, com `lote`, `arquivo_origem` e `linha_origem` | `consolidar_base.py` |
| [`Sprint02/base_validada/`](../Sprint02/base_validada/README.md) | `consultas.csv.gz`, `exclusoes.csv`, `ocorrencias.csv`, `rodadas.csv`, `relatorio_validacao.md` | consultas válidas + coluna `sinalizacoes`; exclusões com regra; ocorrências de cada verificação; SHA-256 da entrada | `validar_base.py` |

O dicionário de dados (as 34 colunas da base) está em
[`Sprint02/base/README.md`](../Sprint02/base/README.md).

### 3.3 Resultados gerados

| Arquivo | Conteúdo | Gerado por |
| --- | --- | --- |
| [`analise_rede-c.md`](../Sprint02/resultados/analise_rede-c.md) | descritiva por tratamento, Friedman, Wilcoxon, falhas, covariáveis | `Sprint01/coleta/analise.py --lote provisoria` |
| [`testes_hipotese.md`](../Sprint02/resultados/testes_hipotese.md) e [`inferencia.json`](../Sprint02/resultados/inferencia.json) | vereditos, tamanhos de efeito, Δ por nome, E-2 exploratório, sensibilidade S1–S6 | `Sprint02/inferencia.py` (bootstrap com 10.000 réplicas, semente 42) |
| [`descritiva.md`](../Sprint02/resultados/descritiva.md) | média e desvio, forma da distribuição, nível por nome, handshakes, covariáveis | `Sprint02/descritiva.py` |
| [`conformidade_metodologica.md`](../Sprint02/resultados/conformidade_metodologica.md) | 14 verificações do dado contra o desenho | `Sprint02/conformidade.py` |
| [`graficos/g1`–`g5`](../Sprint02/resultados/graficos/) | ECDF, Δ por nome, custo do protocolo, série por rodada, sensibilidade (SVG) | `Sprint02/graficos.py` |

### 3.4 Scripts

| Script | Papel | Testes |
| --- | --- | --- |
| [`Sprint01/coleta/ambiente.py`](../Sprint01/coleta/ambiente.py) | confere versões de Python, OpenSSL e bibliotecas; aborta se não baterem | CI |
| [`Sprint01/coleta/validar_rede.py`](../Sprint01/coleta/validar_rede.py) | ficha da rede: upstream do padrão e interceptação da porta 53 | `Sprint01/testes/test_coleta.py` |
| [`Sprint01/coleta/medidor.py`](../Sprint01/coleta/medidor.py) | uma consulta Do53, DoT ou DoH, cronometrada | idem |
| [`Sprint01/coleta/coletor.py`](../Sprint01/coleta/coletor.py) | rodadas: rodízio, sorteio da ordem, cadência, covariáveis, gravação do CSV | idem |
| [`Sprint02/coletar_rede.ps1`](../Sprint02/coletar_rede.ps1) | coleta de 7 dias no Windows, com log e ficha diária (preparado para a coleta definitiva; não usado no lote analisado) | — |
| [`Sprint02/gerar_lista_c3.py`](../Sprint02/gerar_lista_c3.py) | lista de 180 domínios sorteados da Tranco (preparada para a coleta definitiva; não usada no lote analisado) | `Sprint02/testes/test_gerar_lista_c3.py` |
| [`Sprint02/consolidar_base.py`](../Sprint02/consolidar_base.py) | bruto → base | `test_consolidar_base.py` |
| [`Sprint02/validar_base.py`](../Sprint02/validar_base.py) | base → base validada | `test_validar_base.py` |
| [`Sprint01/coleta/analise.py`](../Sprint01/coleta/analise.py), [`estatistica.py`](../Sprint01/coleta/estatistica.py) | estatística (Friedman, Wilcoxon, Holm, bootstrap, Wilson, Cliff) só com biblioteca padrão | `test_estatistica.py` (com conferência opcional contra o SciPy) |
| [`Sprint02/inferencia.py`](../Sprint02/inferencia.py), [`descritiva.py`](../Sprint02/descritiva.py), [`conformidade.py`](../Sprint02/conformidade.py), [`graficos.py`](../Sprint02/graficos.py) | resultados da S02 | `test_inferencia.py`, `test_descritiva.py`, `test_conformidade.py` |

**Versão do coletor que gerou o lote.** O lote foi coletado com o
`coletor.py` do commit **`d1f24fb`** (24/11/2026, 14:11), o último commit que
alterou o coletor antes do início da coleta (14:15). O commit **`e725bd4`**
(14:28) versionou os dados e corrigiu o `validar_rede.py`, sem tocar no
coletor. O coletor atual tem correções posteriores (R8, V5) e **não** gera
exatamente o mesmo tipo de lote (ver [`Reproducao.md`](Reproducao.md), seção 6).

### 3.5 Registros de execução

| Registro | Onde | O que prova |
| --- | --- | --- |
| Log da coleta | `Sprint02/dados/provisoria/rede-c.log` | parâmetros (`rodadas=60 intervalo=10 dominios=piloto zona=-`), versões, semente `911652765`, 60 rodadas, `codigo=0` no fim |
| Execuções do coletor | `Sprint02/base/execucoes.csv` | 1 execução, 60 rodadas previstas = 60 no log, 1 aviso (sem `--zona`), código de saída 0 |
| Rodadas | `Sprint02/base_validada/rodadas.csv` | 60 rodadas com carimbo, instância anycast do 1.1.1.1 (`pop_1111`), consultas excluídas e sinalizações por rodada |
| Ficha da rede | `rede-c_ficha_20261124.json` e o próprio log | classificação (b) e o falso positivo (c) do início ([README do lote](../Sprint02/dados/provisoria/README.md)) |
| Validação | `Sprint02/base_validada/relatorio_validacao.md` | contagem de cada regra; SHA-256 da base de entrada |
| Histórico | Git: `d1f24fb` (coletor), `e725bd4` (dados), `4ea7b77` (base), `5d6015e` (base validada), `d867eef` (D13), `9895f6f` (testes e gráficos), `2d472d3` (descritiva e conformidade), `c5affd6` (D14) | quem fez o quê, quando |
| CI | [`.github/workflows/testes.yml`](../../.github/workflows/testes.yml), job `lab05` | a cada push: testes, bruto inalterado, bases em dia, resultados idênticos aos versionados |

## 4. Ambiente experimental

| Item | Valor |
| --- | --- |
| Sistema | Windows 11 Pro (AMD64) |
| Conexão | Wi-Fi doméstico; o adaptador Ethernet estava desconectado |
| Rede | `rede-c`: roteador `192.168.1.1` (gateway da interface Wi-Fi), que atende na porta 53 e encaminha aos públicos; o DHCP entrega 8.8.8.8 e 1.1.1.1 como DNS |
| Classificação da rede | **(b)**, o padrão encaminha a um público; sem interceptação da porta 53 (`id.server` do 1.1.1.1 respondeu `gru23`; AS do 8.8.8.8 confere) |
| Instâncias anycast do 1.1.1.1 | 12 instâncias, todas no sítio `gru` (São Paulo) ([`descritiva.md`](../Sprint02/resultados/descritiva.md), 5.2) |
| Python | 3.14.0 |
| OpenSSL | 3.0.18 (30/09/2025) |
| Bibliotecas | dnspython 2.9.2, httpx2 2.16.2 e as demais fixadas em [`requirements.txt`](../Sprint01/coleta/requirements.txt) |
| TLS negociado | TLS 1.3 em todas as linhas de DoT (no DoH o lote não registra a versão; V5) |
| Relógio da medida | `time.perf_counter()` |
| Análise | só biblioteca padrão do Python; a CI roda em Python 3.12 (Ubuntu) |

O ambiente foi aprovado pelo `ambiente.py` antes da coleta. As versões estão
gravadas em toda linha do CSV (colunas `versao_python`, `versao_openssl`,
`versao_dnspython`, `versao_httpx`) e no log.

**O que não é registrado, por privacidade** (Protocolo, 6.8): o IP público
da rede, a sub-rede ECS, o provedor e a cidade. A `rede-c` é um identificador
opaco. A conformidade C7 confere que nenhuma coluna da base traz endereço que
identifique a rede.

## 5. Versionamento

| Material | Versionado? | Observação |
| --- | --- | --- |
| Dados brutos do lote `provisoria` | Sim | protegidos pelo manifesto; a CI acusa qualquer alteração |
| Bases consolidada e validada | Sim | geradas de forma determinística (gzip sem data); a CI confere que estão em dia |
| Resultados (.md, .json, .svg) | Sim | a CI regenera e compara com `diff` |
| Scripts e testes | Sim | `Sprint01/coleta/`, `Sprint01/testes/`, `Sprint02/*.py`, `Sprint02/testes/` |
| Lista de 180 domínios e a Tranco congelada | Sim | `Sprint02/dominios/` (para uma coleta futura) |
| Documentação | Sim | `Lab5/Docs/` |
| Rodada da coleta definitiva de 28/11/2026 | **Não** | descartada pela D14; não entra em nenhum resultado |
| Ambiente `.venv/`, caches, saídas de depuração com IP (`*_com_ips.txt`) | Não, de propósito | `Lab5/.gitignore` |

## 6. Rastreabilidade dos resultados

Cada afirmação do relatório aponta para um arquivo gerado, e cada arquivo
gerado sai da base validada por um script testado. A tabela mostra o caminho
dos números principais.

| Afirmação no relatório | Arquivo gerado (seção) | Script | Dado de origem |
| --- | --- | --- | --- |
| 1.1.1.1 2,0 ms mais rápido que o 8.8.8.8 (IC [−3,1; −1,2], p = 0,022) | `testes_hipotese.md` (2) | `inferencia.py` | E-1, 900 consultas, 15 nomes |
| Friedman Q = 20,9, p = 2,8 × 10⁻⁵; W = 0,70 | `testes_hipotese.md` (2) | `inferencia.py` | idem |
| Padrão 10,4 ms mais rápido que o 1.1.1.1 | `testes_hipotese.md` (2) | `inferencia.py` | idem |
| O 1.1.1.1 vence em 12 de 15 nomes; `gnu.org` +59,7 ms | `testes_hipotese.md` (2.1); G2 | `inferencia.py`, `graficos.py` | idem |
| A H-a cai em S1 e S2 | `testes_hipotese.md` (4); G5 | `inferencia.py` | E-1; S1 usa `s_desde_ultima_consulta` e `ttl`; S2 usa `rtt_ms` |
| DoT/DoH com conexão nova: +48 a +114 ms | `testes_hipotese.md` (3); G3 | `inferencia.py` | E-2, 600 consultas, `google.com` |
| Handshake TLS de 17 ms (1.1.1.1) × 69 ms (8.8.8.8) | `descritiva.md` (4) | `descritiva.py` | colunas `t_tcp_ms`, `t_tls_ms` do DoT com conexão nova |
| 0 falhas; IC de Wilson até 0,64% | `analise_rede-c.md` (4) | `analise.py` | colunas `rcode`, `erro` |
| 81% das consultas do E-1 autoaquecidas | `testes_hipotese.md` (4) | `inferencia.py` | `s_desde_ultima_consulta` < `ttl` da consulta anterior |
| 12 instâncias anycast, troca em 56 de 59 passagens | `descritiva.md` (5.2) | `descritiva.py` | coluna `pop_id` |
| 10 de 14 itens do desenho divergentes | `conformidade_metodologica.md` | `conformidade.py` | base validada e log |

**De um número até a linha bruta.** Toda linha da base validada traz
`arquivo_origem` e `linha_origem`. Por exemplo, para conferir as consultas do
1.1.1.1 ao `gnu.org`:

```bash
python -c "import csv,gzip; [print(r['arquivo_origem'], r['linha_origem'], r['latencia_ms']) for r in csv.DictReader(gzip.open('Sprint02/base_validada/consultas.csv.gz','rt',encoding='utf-8')) if r['lote']=='provisoria' and r['experimento']=='E-1' and r['resolvedor']=='1.1.1.1' and r['nome']=='gnu.org']"
```

A linha indicada em `Sprint02/dados/provisoria/rede-c.csv` é a consulta
original, com a mesma latência.

## 7. Checagem final (28/11/2026)

- [x] Base definitiva identificada: base validada, lote `provisoria` (D13, D14).
- [x] Arquivos CSV organizados em bruto → base → base validada, com manifesto.
- [x] Scripts de coleta e análise no repositório, com testes e CI.
- [x] Registros de execução (log, execuções, rodadas, ficha) versionados.
- [x] Ambiente documentado (seção 4) e gravado em toda linha do CSV.
- [x] Rastreabilidade de cada número principal até a linha bruta (seção 6).
- [ ] Ciência do professor sobre a D14 (Protocolo, 8.1), que não depende do repositório.
