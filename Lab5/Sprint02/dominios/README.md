# Lista de domínios de C3 da coleta definitiva (pendência L1)

Gerada em 28/11/2026 por [`../gerar_lista_c3.py`](../gerar_lista_c3.py),
segundo a regra pré-registrada em
[PlanejamentoEPesquisa, 9.7](../../Docs/PlanejamentoEPesquisa.md) e no
[Protocolo](../../Docs/ProtocoloExperimental.md) (R7, D3 e L1). É o
`--dominios` do coletor na coleta definitiva.

| Arquivo | Conteúdo |
| --- | --- |
| `c3.txt` | 180 domínios, `dominio estrato` por linha; a primeira linha é o nome do E-2 sem zona (R7) |
| `qualificacao.csv` | os 199 candidatos testados, na ordem do sorteio, com a resposta de cada resolvedor e se entraram |
| `tranco_947L2.csv.gz` | a lista Tranco usada, inteira, congelada (9,7 MB comprimida) |

## Como a lista foi feita

1. **Fonte.** Lista Tranco de ID permanente
   [`947L2`](https://tranco-list.eu/list/947L2), de 27/11/2026: média de
   30 dias (29/10 a 27/11/2026) de cinco fontes (CrUX, Farsight, Majestic,
   Cloudflare Radar e Umbrella), domínios pagos (PLD). SHA-256 do CSV:
   `98a74ada9d0564cc4d8503f28f8938a8b7efe38f08689abff33cbe505a06f131`.
2. **Estratos** (disjuntos):

   | Estrato | De onde se sorteia | Escolhidos |
   | --- | --- | --- |
   | `global` | posições 1–1.000, sem `.br` | 60 (`wikipedia.org` + 59) |
   | `brasil` | os 500 primeiros `.br` da lista, pela ordem do ranking | 60 |
   | `cauda` | posições 100.001–1.000.000, fora do estrato `brasil` | 60 |

3. **Primeira linha:** `wikipedia.org` (posição 38), escolhida à mão (R7):
   topo global e sem relação com Cloudflare nem Google. É o nome do E-2 no
   modo B.
4. **Sorteio:** cada estrato embaralhado com a semente **20261128**; os
   candidatos foram qualificados nessa ordem até completar 60.
5. **Qualificação:** entra quem devolve NOERROR com ao menos um registro A
   no 1.1.1.1 **e** no 8.8.8.8, em Do53 (tipo A, como no E-1), respeitando a
   cadência R8. Saíram 19 de 199 candidatos: 17 por "NOERROR sem registro
   A" nos dois (o domínio existe mas o ápice não tem endereço, como
   `facebook.net` e `dns.br`), 1 NXDOMAIN em um deles (`resolver.arpa`) e 1
   timeout nos dois (`265g.com`). O motivo de cada um está no
   `qualificacao.csv`.

O sorteio é reprodutível (mesma lista e mesma semente dão a mesma ordem). A
qualificação depende do DNS no dia, por isso o resultado dela fica gravado e
não é recalculado.

## Limites declarados

- **O padrão de cada rede não entrou na qualificação**, porque muda de rede
  para rede. A rodada de teste (Protocolo, 6.4) é a qualificação dele: um
  domínio que falhe só no padrão de uma rede aparece como falha atribuível ao
  resolvedor (Planejamento 10.4).
- **Domínios ligados aos resolvedores comparados** aparecem pelo sorteio:
  `googleapis.com`, `google.de` e `cloudflarestorage.com`, todos no estrato
  `global`. Não foram retirados, porque a regra não manda retirar, e
  retirá-los depois de ver o sorteio seria escolha a posteriori. Ficam
  identificáveis para a sensibilidade S5 (Planejamento 10.6, item 5).
- **A Tranco inclui o Cloudflare Radar** como uma de cinco fontes
  (Planejamento 9.7). O viés a favor do 1.1.1.1 fica atenuado, e não
  eliminado.
- A lista **não é** amostra dos domínios que um usuário brasileiro acessa:
  os estratos servem para mostrar se o resultado muda com a popularidade.

## Regerar (só se o grupo decidir trocar a lista)

```bash
# a partir de Lab5/, com a .venv da coleta
python Sprint02/gerar_lista_c3.py --tranco Sprint02/dominios/tranco_947L2.csv.gz
```

Trocar a lista **depois** do início da coleta definitiva invalida o rodízio
(V1) e a comparação entre redes. A lista vale do primeiro ao último dia, nas
três redes.
