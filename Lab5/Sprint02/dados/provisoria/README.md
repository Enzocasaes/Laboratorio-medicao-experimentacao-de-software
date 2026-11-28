# Coleta provisória — rede-c

> **Decisão D13 (24/11/2026): estes são os dados do experimento.** Não há
> tempo para a coleta de 7 dias, e este lote passa a ser a base da análise do
> Lab05 ([ProtocoloExperimental, 8.1](../../../Docs/ProtocoloExperimental.md#81-decisões-fechadas)).
> Os arquivos não foram movidos nem renomeados, e o lote continua `provisoria`
> na base, para o manifesto e os hashes do bruto não mudarem. Os desvios da
> tabela abaixo **continuam valendo** e limitam o que o relatório pode
> concluir (seção "Alcance", no fim).
>
> **Ratificada pela D14 (28/11/2026):** com um só participante e sem tempo
> para os 7 dias, este lote é a base **final** da S02.

É uma coleta **curta**, feita em 24/11/2026
antes de o protocolo estar pronto (ProtocoloExperimental.md, seção 9), porque
os dados eram necessários no mesmo dia. Uma coleta de 7 dias chegou a ser
iniciada e foi interrompida depois de 1 rodada; essa rodada foi descartada.

| Item | Valor | Desvio do protocolo |
| --- | --- | --- |
| Modo | B (sem zona; D1 pendente) | Previsto como contingência |
| Lista de C3 | 15 domínios de piloto, embutidos no coletor | **Sim.** L1 pendente; a seção 8.2 diz que esta lista "não serve" para a definitiva |
| Data de início | 24/11/2026, só nesta rede | **Sim.** D5 pendente; as três redes não começaram juntas |
| Rodadas e intervalo | 60 × 10 s (≈ 10 min), em vez de 336 × 1800 s (7 dias) | **Sim.** Sem variação por faixa horária nem entre dias (Q4 limitada). Com 10 s entre rodadas e 5 domínios por subconjunto, cada nome de C3 volta a ser consultado a cada ≈ 30 s, então o cache fica mais quente que no desenho |
| Conexão | Wi-Fi (desktop sem cabo) | Cabo é preferível (6.1) |
| DNS padrão | O roteador da rede, e não o DNS entregue por DHCP | **Sim.** Ver abaixo |

## Por que o padrão é o roteador

O DHCP desta rede entrega **8.8.8.8 e 1.1.1.1** (configurados no roteador, e
não à mão na máquina). Pela R6 literal, o `padrao` seria 8.8.8.8, o mesmo
tratamento que o Google, e a comparação "padrão × público" perderia o
sentido. O roteador também atende na porta 53 e encaminha para a Cloudflare e
para o Google, então foi usado como `padrao`. A rede é classificada como
**(b)**: a comparação se lê como "encaminhador local com cache × acesso
direto". A decisão é do participante C, tomada em 24/11/2026, e precisa ser
levada ao grupo antes da coleta definitiva.

**Endereço do padrão: divergência explicada (28/11/2026).**
O log registra `nameservers configurados no sistema: 192.168.2.1, 8.8.8.8,
1.1.1.1`, mas o padrão sondado e medido foi **`192.168.1.1`**. Verificado na
mesma máquina em 28/11/2026 (`Get-NetAdapter`, `Get-NetRoute`,
`Get-DnsClientServerAddress`):

| Interface | Estado | Endereço | Rota padrão | DNS configurado |
| --- | --- | --- | --- | --- |
| Wi-Fi | conectada | 192.168.1.190 (DHCP) | **192.168.1.1** | 8.8.8.8, 1.1.1.1 |
| Ethernet | **desconectada** | 169.254.x (sem rede) | — | 192.168.2.1 |

O `192.168.2.1` é um DNS que ficou gravado no adaptador **Ethernet, sem
cabo**, e não pertence a esta rede; o dnspython lista os servidores de todos
os adaptadores, inclusive os desconectados. A coleta usa o Wi-Fi, cujo
gateway é o `192.168.1.1`, o roteador que atende na porta 53 (R6-b,
Protocolo 8.2). Não há dupla NAT.

## A ficha da rede: o que o log registra

*Seção corrigida em 28/11/2026 (auditoria da S02): a versão anterior dizia que
a correção tinha sido feita antes do início e que a classificação ficou (b) e
estável. O log mostra outra sequência.*

| Hora (24/11, BRT) | Evento | Fonte |
| --- | --- | --- |
| 14:11 | Commit `d1f24fb`: o `validar_rede.py` passa a alternar 1.1.1.1 e 8.8.8.8 na consulta de AS à Team Cymru | git |
| 14:15 | Ficha do início da coleta: **(c), interceptação**, porque o AS do 1.1.1.1 veio vazio ("?") e AS vazio contava como "não bate". Upstream do padrão: **Google** (AS15169) | `rede-c.log`, linhas 2–16 |
| 14:15–14:25 | Coleta das 60 rodadas | `rede-c.log` |
| 14:28 | Segunda correção (AS indeterminado não acusa interceptação) e **ficha refeita depois da coleta**: (b), upstream do padrão **Cloudflare** (AS13335) | nota no fim do `rede-c.log`; commit `e725bd4` |

Consequências, que valem para a leitura dos resultados:

- A ficha versionada (`rede-c_ficha_20261124.json`) é a **refeita**, gerada
  com o instrumento já alterado. A ficha do início, (c), foi **sobrescrita**
  (mesmo nome de arquivo) e só sobrevive no texto do log.
- A classificação (c) foi um falso positivo do instrumento: o AS do 8.8.8.8
  bateu, e o `id.server` do 1.1.1.1 respondeu (`gru23`), o que não acontece
  quando a porta 53 é interceptada.
- O upstream do padrão **mudou entre as duas fichas** (Google, depois
  Cloudflare). Coerente com um roteador que recebe os dois públicos por DHCP e
  alterna entre eles; não é estável. Ver a seção seguinte.
- Para a coleta definitiva, o `coletar_rede.ps1` grava a ficha **antes** do
  coletor e não a sobrescreve no mesmo dia (`Write-Ficha` pula se o arquivo
  existe).

## Arquivos

- `rede-c.csv`: consultas.
- `rede-c.log`: saída de erros do coletor (versões, semente, rodadas, avisos)
  e das fichas.
- `rede-c_ficha_AAAAMMDD.json`: uma ficha por dia.

Estes arquivos são **brutos** e não se editam. Eles entram na base consolidada
como lote `provisoria`; ver [`../../base/README.md`](../../base/README.md).

## Alcance como dados do experimento (D13)

Resultado da análise: [`../../resultados/analise_rede-c.md`](../../resultados/analise_rede-c.md),
gerado da base validada com `--lote provisoria` e 10.000 réplicas.

| Pergunta | O que estes dados permitem | Por quê |
| --- | --- | --- |
| Q1 / H-a (resolvedores, E-1) | **Inferência**: Friedman, Wilcoxon com Holm, IC por bootstrap | A unidade em C3 é o nome: 15 domínios, 20 rodadas cada |
| Q2 / H-b (cache, C1 × C2 × C3) | **Nada**: só C3 foi coletada | Sem a zona do grupo (D1, modo B) |
| Q3 / H-c (DoT e DoH × Do53, E-2) | **Só descritiva** (Δ das medianas, sem IC nem p) | A unidade é a janela de 6 h, e 10 minutos cabem numa janela só |
| Q4 (falhas, M8) | Descritiva: 0 falhas em 1.500 consultas, IC de Wilson | Período curto demais para eventos raros |
| Variação por horário, por dia ou entre redes | **Nada** | Uma rede, 10 minutos, um dia |

Ameaças a declarar no relatório: uma única rede (validade externa); cache
mais quente que no desenho, porque cada nome de C3 volta a cada ≈ 30 s
(validade interna, superestima o acerto de cache); Wi-Fi; lista de piloto,
sem estratos de popularidade; padrão = roteador, a rede é **(b)**, e a
comparação "padrão × público" se lê como "encaminhador local com cache ×
acesso direto".
