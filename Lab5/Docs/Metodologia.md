# Lab05 — Metodologia consolidada do experimento

**Issue 03 · Participante A · 28/11/2026**

Este documento reúne, numa só versão, a metodologia do experimento: o que foi
planejado na Sprint 01, o que mudou na revisão do protocolo da Sprint 02 e o
que de fato foi executado. É a base da seção de metodologia do
[relatório final](RelatorioFinal.md).

| Documento de origem | O que vem dele | Situação |
| --- | --- | --- |
| [`PlanejamentoEPesquisa.md`](PlanejamentoEPesquisa.md) (S01, v3) | pergunta, GQM, métricas, desenho planejado, sete categorias (seção 8, revisada na S02) | registro da S01 |
| [`ProtocoloExperimental.md`](ProtocoloExperimental.md) (S02, v1.1) | hipóteses consolidadas (R1–R4), variáveis, tratamentos (R6), procedimento, decisões D13 e D14 | **normativo** na S02 |
| [`DefinicaoDasMetricas.md`](DefinicaoDasMetricas.md), [`PlanoDeAnalise.md`](PlanoDeAnalise.md), [`PlanoDeInstrumentacao.md`](PlanoDeInstrumentacao.md) | operacionalização das métricas, estatística, configuração dos protocolos | apoio |
| [`../Sprint02/resultados/conformidade_metodologica.md`](../Sprint02/resultados/conformidade_metodologica.md) | 14 verificações do dado coletado contra o desenho | gerado |

Onde o planejado e o executado diferem, este texto diz as duas coisas, e o
executado é o que vale para ler os resultados.

---

## 1. Objeto de estudo

O objeto é o **1.1.1.1**, resolvedor DNS recursivo público da Cloudflare,
lançado em 01/04/2018 [R3]. Ele atende em DNS tradicional (Do53, porta 53),
DNS over TLS (DoT, porta 853) e DNS over HTTPS (DoH, porta 443) [R1][R4]. No
Brasil, em 16/11/2026, 7,5% dos usuários amostrados pelo APNIC Labs tinham
consultas atendidas por ele, contra 24,1% do Google Public DNS [R8]. A escolha
e as evidências de que o serviço é real, está em operação e tem alto impacto
estão nas seções 1 a 5 do planejamento.

## 2. Objetivo e pergunta de pesquisa

### 2.1 Objetivo (GQM)

Analisar o serviço público de resolução DNS 1.1.1.1, **com o propósito de**
avaliá-lo e compará-lo, **com respeito a** desempenho (latência) e
confiabilidade (falhas e estabilidade), **do ponto de vista de** usuários e
administradores de rede que escolhem qual resolvedor configurar, **no contexto
de** redes de acesso brasileiras usadas pelo grupo, comparado com o 8.8.8.8 e
com o resolvedor padrão da rede, em Do53, DoT e DoH.

O objetivo planejado incluía "durante pelo menos 7 dias". A coleta executada
durou cerca de 10 minutos (D13, D14), e por isso esse trecho descreve o
desenho, e não o que os dados cobrem (seção 7).

### 2.2 Pergunta de pesquisa

> **RQ.** Nas redes de acesso brasileiras usadas pelo grupo, o resolvedor
> público 1.1.1.1 resolve nomes **mais rápido e com menor variabilidade** do
> que o Google Public DNS (8.8.8.8) e o resolvedor padrão da rede? Quanto de
> latência os protocolos cifrados (DoT e DoH) acrescentam em relação ao DNS
> tradicional (Do53), com conexão nova e com conexão reaproveitada?

A pergunta foi mantida sem mudança da S01 à S02. Como a coleta analisada
cobre uma única rede doméstica, o relatório final
([`RelatorioFinal.md`](RelatorioFinal.md), seção 1) apresenta a RQ com o
escopo efetivamente observado ("Na rede de acesso doméstica avaliada pelo grupo
(rede-c), [...]"); as respostas não se estendem às redes de acesso brasileiras
em geral. Ela é mensurável no cliente:
cada consulta produz um tempo em milissegundos e um resultado (sucesso ou tipo
de falha), sem depender de dados internos dos operadores.

## 3. Modelo GQM

### 3.1 Perguntas

| ID | Pergunta | Sub-experimento | Executada na S02? |
| --- | --- | --- | --- |
| **Q1** | Latência Do53 do 1.1.1.1 × 8.8.8.8 × padrão, no estado natural de cache | E-1, C3 | **Sim**, com inferência |
| **Q2** | Como a comparação muda com o estado de cache (C1 sem cache, C2 cache quente, C3 natural) | E-1, C1–C3 | **Não**: depende da zona DNS do grupo (D1), que não existiu |
| **Q3** | Quanto DoT e DoH acrescentam ao Do53, com conexão nova e reaproveitada | E-2 | **Sim**, só exploratória |
| **Q4** | Taxa de falhas, dispersão e variação por faixa horária | E-1 e E-2 | **Em parte**: falhas e dispersão, sem faixa horária |

### 3.2 Métricas

| ID | Métrica | Definição resumida | Responde | Usada na S02? |
| --- | --- | --- | --- | --- |
| **M1** | Latência de resolução | do envio à resposta decodificada; com conexão nova, inclui os handshakes; `time.perf_counter()` no cliente | Q1–Q4 | Sim |
| **M2** | Mediana e p95 | percentis 50 e 95 de M1 por tratamento; p95 só com ≥ 100 observações | Q1, Q4 | Sim |
| **M3** | Diferença pareada (Δ) | Δ = M1(1.1.1.1) − M1(comparador) no bloco; mediana por unidade de inferência; IC 95% por bootstrap por conglomerado | Q1, Q2 | Sim |
| **M4** | Tamanho de efeito | r = \|Z\|/√n do Wilcoxon (principal) e δ de Cliff (descritivo) [R17][R32] | Q1, Q2 | Sim |
| **M5** | Taxa de vitória | % de blocos em que o 1.1.1.1 foi mais rápido por mais de 1 ms | Q1, Q2 | Sim |
| **M6** | Checagem do estado de cache | confere se C1 e C2 produziram o estado pretendido, pelo TTL conhecido da zona | Q2 | Não (sem zona) |
| **M7** | Custo do protocolo cifrado | Δ = M1(DoX) − M1(Do53), com conexão nova e reaproveitada | Q3 | Sim |
| **M8** | Taxa de falhas | (timeouts + SERVFAIL + REFUSED + erros de transporte) ÷ consultas válidas; timeout de 2 s; IC de Wilson [R37] | Q4 | Sim (0 falhas) |
| **M9** | Dispersão | IQR e IQR ÷ mediana | Q4 | Sim |
| **M10** | Variação por faixa horária | M2 e M8 por faixa de 6 h, horário de Brasília | Q4 | Não (uma faixa) |
| **M11** | RTT de rede | `connect` TCP à porta 443 dos públicos (53 do padrão), uma vez por rodada | covariável | Sim |
| **M12** | Reconexão | se a conexão "reaproveitada" precisou reabrir | validação do E-2 | Sim (0 em 240) |

### 3.3 Relação entre objetivo, perguntas e métricas

```text
GOAL: avaliar desempenho e confiabilidade do 1.1.1.1 para quem escolhe o resolvedor
│
├── Q1 Latência Do53, estado natural ───── M1, M2, M3, M4, M5    (+ M11 covariável)
├── Q2 Latência por estado de cache ────── M1–M5, M6              [não executada]
├── Q3 Custo do DNS cifrado ────────────── M1, M7, M12           (+ M11 covariável)
└── Q4 Confiabilidade e estabilidade ───── M1, M2, M8, M9, M10    [M10 sem dado]
```

## 4. Hipóteses

Δ = latência do primeiro tratamento − latência do segundo, pareada no bloco e
resumida pela mediana na unidade de inferência. Todas as hipóteses são
testadas por rede.

| ID | Enunciado | H₀ | Unidade | Teste | Papel | Situação na S02 |
| --- | --- | --- | --- | --- | --- | --- |
| **H-a** | Em Do53, o 1.1.1.1 tem mediana de latência menor que o 8.8.8.8 | mediana de Δ(1.1.1.1 − 8.8.8.8) = 0, em C3 | nome | Wilcoxon pareado bilateral [R43], Holm [R36] | **Primária** | Testada |
| **H-b** | O padrão é o mais rápido com cache quente e perde a vantagem quando há recursão | Δ(padrão − público) = 0 em C1 e em C2 | janela de 6 h | Wilcoxon por condição, Holm | Secundária, só com a zona | **Não testável** (sem C1 e C2) |
| **H-c1** | Com conexão nova, DoT e DoH custam dezenas de ms a mais que o Do53 | Δ(DoX nova − Do53) = 0 | janela de 6 h | Wilcoxon, Holm na família E-2 | Secundária | **Não testável** (1 janela); exploratória |
| **H-c2** | Com conexão reaproveitada, o custo de DoT e DoH cai para poucos ms | IC 95% de Δ(DoX reaproveitada − Do53) fora de ±5 ms | janela de 6 h | IC por bootstrap por conglomerado; margem de equivalência de 5 ms | **Primária** | **Não testável** (1 janela); exploratória |
| — | Q4 (falhas, dispersão) | sem hipótese confirmatória | — | descrição com IC | Descritiva | Descrita |

**Regras de decisão fixadas antes da análise** (Protocolo, 3.2):

- **R1.** O teste é bilateral. A hipótese só é **sustentada** com p (Holm)
  < 0,05 **e** o sinal previsto. Os pilotos já tinham mostrado inversões, e
  por isso o teste unilateral foi descartado.
- **R2.** A H-c2 é uma afirmação de diferença pequena. Ela é sustentada quando
  o IC 95% da mediana de Δ cabe inteiro em ±5 ms. A margem vem do piloto
  (Δ com conexão reaproveitada entre −2,5 e +2,5 ms, RTT de 9 a 15 ms).
- **Famílias de Holm.** E-1: {1.1.1.1 × 8.8.8.8, 1.1.1.1 × padrão}. E-2: {DoT,
  DoH} × {nova, reaproveitada} contra o Do53, por resolvedor.
- **Teste global.** Friedman [R35] sobre os três resolvedores do E-1, com W de
  Kendall como concordância.

## 5. Variáveis

| Tipo | Variável | Níveis ou unidade |
| --- | --- | --- |
| Independente (principal) | Resolvedor | `1.1.1.1` · `8.8.8.8` · `padrao` |
| Independente | Protocolo | Do53 · DoT · DoH |
| Independente | Estado da conexão | `unica` (Do53) · `nova` · `reaproveitada` |
| Independente | Condição de cache | C1 · C2 · C3 (executada: só **C3**) |
| Dependente | Latência (M1) | ms |
| Dependente | Resultado (M8) | NOERROR · timeout · SERVFAIL · REFUSED · erro de transporte |
| Bloco | Rede × rodada × posição (nome) | `rede-c`; 60 rodadas; 15 nomes |
| Covariáveis | RTT (M11), ponto de presença do 1.1.1.1 (`id.server`), TTL retornado, tempo desde a última consulta ao mesmo par, handshakes TCP e TLS | ms, texto, s |
| Controle | Pilha do cliente | Python 3.14.0 · OpenSSL 3.0.18 · dnspython 2.9.2 · httpx2 2.16.2, fixadas |

**Unidades.** Observação = consulta. Pareamento = bloco (rede × rodada ×
nome). Inferência = **nome** no E-1 em C3, e **janela de 6 h** no E-2 (e em C1
e C2, se existissem). Usar a consulta como unidade seria pseudorreplicação: as
20 consultas de um nome não são independentes.

## 6. Tratamentos

| Tratamento | Do53 | DoT | DoH | Identificador |
| --- | --- | --- | --- | --- |
| **Cloudflare DNS** | `1.1.1.1:53` | `1.1.1.1:853`, SNI `cloudflare-dns.com` | `POST https://1.1.1.1/dns-query`, HTTP/2 | `1.1.1.1` |
| **Google Public DNS** | `8.8.8.8:53` | `8.8.8.8:853`, SNI `dns.google` | `POST https://8.8.8.8/dns-query`, HTTP/2 | `8.8.8.8` |
| **DNS padrão** | o roteador da rede, porta 53 | — | — | `padrao` |

**Configuração comum** (D6, revalidada em Windows): consulta do tipo A,
EDNS0 com 1.232 bytes e sem o bit DO, timeout de 2 s com uma tentativa,
`TCP_NODELAY`, TLS 1.3, DoH por POST em HTTP/2 direto no endereço IP. Os dois
públicos são medidos só em IPv4, com o mesmo endereço anycast nos três
protocolos. As consultas vão direto ao IP do resolvedor, sem passar pelo
cache do sistema operacional.

**O DNS padrão, como foi executado.** A regra do protocolo (R6) define o
padrão como o resolvedor que a rede entrega por DHCP. Na `rede-c`, o DHCP
entrega **8.8.8.8 e 1.1.1.1**, e o padrão seria o próprio Google. Pela regra
R6-b (ratificada na D14), o padrão passou a ser o **roteador da rede**
(`192.168.1.1`, gateway da interface Wi-Fi), que atende na porta 53, guarda
cache e encaminha aos públicos. A validação da rede (seção 8.3) classificou a
rede como **(b), o padrão encaminha a um público**. Por isso, toda comparação
"padrão × público" se lê como **"cache do roteador doméstico × acesso direto
ao público"**, e não como um terceiro resolvedor independente.

**Sub-experimentos executados (modo B, sem zona do grupo):**

| Sub-experimento | Resolvedores | Protocolo × conexão | Cache | Nomes por rodada | Consultas por rodada |
| --- | --- | --- | --- | --- | --- |
| **E-1** | 3 | Do53 | C3 | 5 (um de 3 subconjuntos dos 15 domínios) | 15 |
| **E-2** | 2 públicos | Do53, DoT nova, DoT reaproveitada, DoH nova, DoH reaproveitada | C3 (nome real) | 1 (`google.com`) | 10 |
| **Total** | | | | | **25** |

## 7. Procedimento experimental

### 7.1 O que foi planejado

Três redes (uma por participante), 7 dias corridos, 336 rodadas a cada 30 min,
80 nomes por rodada (60 de C3 sorteados de 180 domínios em três estratos, mais
10 de C1 e 10 de C2 numa zona DNS do grupo), cerca de 340 consultas por rodada
(Protocolo, 5.2 e 6.5).

### 7.2 O que foi executado

Pelas decisões **D13** (24/11/2026) e **D14** (28/11/2026), a base final da S02
é uma coleta curta, feita antes de o protocolo estar fechado. A coleta de 7
dias chegou a ser iniciada em 28/11/2026 às 17:12 e foi interrompida depois de
1 rodada, por falta de tempo. Essa rodada foi descartada e não está versionada.

| Item | Valor executado |
| --- | --- |
| Rede | `rede-c`: rede doméstica, Wi-Fi, Windows 11 (AMD64) |
| Data e horário | 24/11/2026, das 14:15:38 às 14:25:29 (UTC−3) |
| Rodadas | 60, a cada 10 s (≈ 9 min 51 s) |
| Domínios de C3 | 15 domínios do piloto, escolhidos à mão, em 3 subconjuntos de 5 (rodízio); cada domínio em 20 rodadas |
| Nome do E-2 | `google.com` |
| Consultas | 1.500 (900 no E-1, 600 no E-2); 0 falhas; 0 exclusões |
| Ordem | sorteada a cada rodada, sobre a rodada inteira; semente 911652765, registrada no log |
| Covariáveis por rodada | RTT TCP de cada resolvedor; `id.server` do 1.1.1.1 (instância anycast) |
| Validação da rede | ficha com classificação (b), sem interceptação da porta 53 (seção 7.4) |
| Instrumento | `Sprint01/coleta/coletor.py` na versão do commit `d1f24fb` |

### 7.3 Passo a passo executado

1. **Ambiente.** `ambiente.py` conferiu Python, OpenSSL e as bibliotecas
   fixadas no `requirements.txt`, e aprovou o ambiente.
2. **Ficha da rede.** `validar_rede.py` sondou o padrão (20 consultas que
   revelam o AS do upstream) e procurou interceptação da porta 53 (AS dos
   públicos e `id.server` do 1.1.1.1).
3. **Coleta.** `coletor.py` com os parâmetros que o log registra na primeira
   linha: `rodadas=60 intervalo=10 padrao=padrao (roteador) dominios=piloto
   zona=-`. Ou seja, padrão = roteador `192.168.1.1`, sem `--zona` (modo B) e
   sem `--dominios` (lista de piloto embutida). A saída de erros foi para
   `rede-c.log`.
4. **Em cada rodada:** escolher o subconjunto de C3 (rodízio), montar as 25
   consultas, sortear a ordem, medir o RTT e o `id.server`, executar as
   consultas e gravar uma linha por consulta (30 colunas).
5. **Consolidação.** `consolidar_base.py` copiou o bruto para a base, com
   SHA-256 de cada arquivo no manifesto.
6. **Validação.** `validar_base.py` verificou ausentes, duplicatas, tipos e
   valores, aplicou as regras de exclusão (nenhuma consulta excluída) e
   sinalizou 75 latências discrepantes no lote, sem removê-las.
7. **Análise.** `analise.py`, `inferencia.py`, `descritiva.py`,
   `conformidade.py` e `graficos.py` sobre a base validada, lote `provisoria`.
   O bootstrap usa semente fixa (42), e a CI confere que os resultados
   versionados saem idênticos.

### 7.4 Ocorrências do procedimento

- **Ficha refeita depois da coleta.** A ficha do início deu (c), interceptação,
  por um falso positivo do instrumento (o AS do 1.1.1.1 veio vazio). O
  instrumento foi corrigido e a ficha refeita às 14:28 deu (b). A ficha do
  início só sobrevive no log
  ([README do lote](../Sprint02/dados/provisoria/README.md)).
- **Upstream do padrão variável.** Na ficha do início o roteador encaminhava
  ao Google, e na refeita, à Cloudflare. O roteador recebe os dois públicos por
  DHCP e alterna entre eles.
- **Desvios do protocolo** (conformidade, 10 de 14 itens divergentes): 1 rede
  em vez de 3; 10 minutos em vez de 7 dias; 10 s em vez de 30 min entre
  rodadas; 15 domínios em vez de 180; só C3; pico de 10 consultas por segundo a
  cada público (regra: 1/s); consultas de um bloco até 1,8 s distantes; versão
  HTTP e handshakes do DoH não registrados. As três últimas foram corrigidas no
  coletor depois da coleta (Protocolo, R8 e V5).

### 7.5 Análise estatística

| Etapa | Método |
| --- | --- |
| Descritiva | mediana, p95, IQR e IQR ÷ mediana por tratamento; média e desvio só como complemento; ECDF |
| E-1 (Q1) | Friedman sobre as medianas por nome; Wilcoxon pareado bilateral com Holm; r e δ de Cliff; taxa de vitória |
| Intervalos | bootstrap por conglomerado (reamostra nomes ou rodadas inteiras), 10.000 réplicas, percentil [R33][R34] |
| E-2 (Q3) | unidade pré-registrada (janela de 6 h) com 1 valor: não testável; leitura exploratória com a rodada como unidade, declarada como desvio |
| Q4 | contagem de falhas com IC de Wilson |
| Sensibilidade (H-a) | S1 sem consultas autoaquecidas; S2 descontando o RTT; S3 sem troca de sítio; S4 timeouts como 2.000 ms; S5 sem estrato enviesado (não se aplica); S6 sem discrepantes |

## 8. Classificação da pesquisa (sete categorias, revisadas)

Revisadas em 28/11/2026 contra o que foi executado. As justificativas
completas estão na seção 8 do [planejamento](PlanejamentoEPesquisa.md).

| Categoria | Classificação | Justificativa resumida |
| --- | --- | --- |
| **Natureza** | Aplicada | apoia uma decisão prática: qual resolvedor e qual protocolo configurar [R39] |
| **Objetivos** | Explicativa na Q1; descritiva e exploratória na Q3 e na Q4; Q2 não executada | só a Q1 teve hipótese testada com teste confirmatório |
| **Abordagem** | Quantitativa | todas as variáveis dependentes são numéricas e a análise é estatística |
| **Procedimentos** | Experimental, apoiada por pesquisa documental | tratamentos manipulados, blocos completos e ordem sorteada (conformidade C8 e C9); seções 1 a 5 do planejamento em fontes documentais |
| **Temporalidade** | Transversal com medidas repetidas | 60 rodadas em ≈ 10 minutos de uma tarde; não houve a coleta longitudinal de 7 dias (D14) |
| **Controle das variáveis** | Experimento controlado de campo, em blocos completos aleatorizados, em um único local | todo nome recebe todos os tratamentos em ordem sorteada; internet real, sem controle de rota; uma rede só; domínios escolhidos à mão |
| **Nível de evidência** | Estudo aleatorizado único e pequeno, de um único local: evidência preliminar, de alcance local | desenho aleatorizado [R38], mas n = 15 nomes, efeito frágil na sensibilidade, uma rede e 10 minutos |

A conferência dos **nomes** dos níveis com o material da Aula 8 continua
pendente, porque o material não está no repositório (D10).

## 9. Alcance efetivo

| Elemento | Como foi planejado | O que os dados da S02 cobrem |
| --- | --- | --- |
| Redes | três | **uma** (`rede-c`), em Wi-Fi |
| Duração | 7 dias | **9 min 51 s** de uma tarde |
| Q1 (H-a) | inferência por rede, 180 nomes | inferência numa rede, 15 nomes |
| Q2 (H-b) | C1 × C2 × C3 | **sem dados** (modo B) |
| Q3 (H-c1, H-c2) | janela de 6 h | **só exploratória** (1 janela) |
| Q4 | falhas e faixa horária | 0 falhas em 10 minutos; sem faixa horária |

As ameaças à validade e as limitações que decorrem desse alcance estão em
[`AmeacasAValidade.md`](AmeacasAValidade.md).

---

**Referências.** Numeração de [`PlanejamentoEPesquisa.md`](PlanejamentoEPesquisa.md),
seção 12. O relatório final usa numeração própria ([1] a [35]), na seção 6
de [`RelatorioFinal.md`](RelatorioFinal.md).
