# Relatório de Laboratório — Lab05

**Desempenho e confiabilidade do resolvedor DNS público 1.1.1.1 em uma rede de acesso brasileira**

> **Rascunho v0.1 — 28/11/2026 (Issue 06).** Estrutura do template da
> disciplina (`Template_Relatorio_Laboratorio (1).docx`, na raiz do
> repositório), com as contribuições integradas:
> metodologia ([`Metodologia.md`](Metodologia.md), Participante A), dados,
> evidências e reprodução ([`Evidencias.md`](Evidencias.md) e
> [`Reproducao.md`](Reproducao.md), Participante B), resultados, impacto e
> conclusões ([`../Sprint02/resultados/README.md`](../Sprint02/resultados/README.md),
> [`Impacto.md`](Impacto.md) e [`Conclusoes.md`](Conclusoes.md), Participante C).
> As informações que faltam estão marcadas com **[Pendente]** e listadas na
> seção 6.

| Campo | Valor |
| --- | --- |
| Curso | Engenharia de Software |
| Disciplina | Laboratório de Experimentação de Software |
| Turno / Período | Noite / 6º |
| Professor | Danilo Maia |
| Laboratório | Lab05 — Experimento com software em operação: o resolvedor DNS 1.1.1.1 |
| Grupo (trio) | **[Pendente]** Participante A · Participante B · Enzo Casaes Figueiró (Participante C) |
| Repositório | https://github.com/Enzocasaes/Laboratorio-medicao-experimentacao-de-software (pasta `Lab5/`) |
| GitHub Projects | **[Pendente]** link do board |
| Data de entrega | **[Pendente]** |

---

## 1. Introdução

Toda vez que um aparelho acessa um nome como `www.exemplo.com.br`, um
resolvedor DNS traduz esse nome para um endereço IP. Em geral essa tarefa fica
com o resolvedor do provedor, mas qualquer usuário ou administrador pode
configurar um resolvedor público no lugar. O **1.1.1.1**, da Cloudflare, se
apresenta como o resolvedor público mais rápido [R1], com base em um ranking
que mede a partir de pontos de monitoramento espalhados pelo mundo [R13]. A
latência que um usuário brasileiro percebe, porém, depende da distância até o
ponto de presença anycast mais próximo, da rota do provedor e do estado do
cache, e nada disso aparece nesse ranking. O uso no Brasil é alto: em
16/11/2026, 7,5% dos usuários amostrados pelo APNIC Labs tinham consultas
atendidas pelo 1.1.1.1, e 24,1% pelo Google Public DNS [R8]. A escolha também
mudou com o DNS cifrado (DoT e DoH), que acrescenta handshakes TCP e TLS
[R22][R23][R24].

**Questão de pesquisa.**

> **RQ.** Nas redes de acesso brasileiras usadas pelo grupo, o resolvedor
> público 1.1.1.1 resolve nomes **mais rápido e com menor variabilidade** do
> que o Google Public DNS (8.8.8.8) e o resolvedor padrão da rede? Quanto de
> latência os protocolos cifrados (DoT e DoH) acrescentam em relação ao DNS
> tradicional (Do53), com conexão nova e com conexão reaproveitada?

Ela se desdobra em quatro perguntas operacionais (GQM, seção 3.5): **Q1**
latência Do53 dos três resolvedores; **Q2** efeito do estado de cache; **Q3**
custo de DoT e DoH; **Q4** falhas e estabilidade.

**Hipóteses informais, antes dos dados.**

- **H-a:** em Do53, o 1.1.1.1 é mais rápido que o 8.8.8.8 (alegação do
  operador).
- **H-b:** o resolvedor padrão da rede é o mais rápido quando a resposta está
  em cache, por estar mais perto, e perde a vantagem quando precisa de
  recursão.
- **H-c:** com conexão nova, DoT e DoH custam dezenas de milissegundos a mais
  que o Do53; com conexão reaproveitada, poucos milissegundos.

**Contribuições próprias do grupo** (detalhadas na seção 3.6): a separação
entre conexão nova e reaproveitada no custo do DNS cifrado; o RTT de rede e a
instância anycast como covariáveis; a validação de cada rede (encaminhamento
e interceptação da porta 53); as análises de sensibilidade com margem de
equivalência pré-registrada; e uma cadeia de dados verificada pela CI, do CSV
bruto ao gráfico.

## 2. Contexto

**Contexto acadêmico.** O Lab05 é o último laboratório da disciplina. Os
anteriores mineraram dados de repositórios e de CI (Lab01 e Lab03), compararam
tratamentos com teste pareado de Wilcoxon (Lab02) e simularam testes de
hipótese (Lab04). O Lab05 aplica esse ferramental a um **software em operação**
escolhido pelo grupo, num experimento controlado de campo: o grupo manipula os
tratamentos (resolvedor e protocolo) e mede o efeito no cliente. Foi
organizado em sprints: S01, planejamento e pilotos; S02, protocolo, coleta e
análise; S03, consolidação e relatório.

**O objeto de estudo.** O 1.1.1.1 é um resolvedor DNS recursivo público,
lançado em 01/04/2018 [R3], que atende em Do53 (porta 53), DoT (853) e DoH
(443) [R1][R4] e declara média de 1,9 trilhão de consultas por dia [R7]. Em
14/07/2025, uma falha deixou o serviço indisponível por 62 minutos para a
maioria dos usuários [R6]. O que se mede aqui é o tempo de resolução no
cliente, da consulta à resposta decodificada, e o resultado de cada consulta.

**Base conceitual.** O objetivo segue o GQM de Basili, Caldiera e Rombach
[R15] e o modelo de escopo de experimentos de Wohlin et al. [R18], que também
dá a classificação das ameaças à validade. A classificação da pesquisa usa
Prodanov e Freitas [R39] e a hierarquia de evidências de Kitchenham [R38]. A
estatística é não paramétrica: Friedman [R35], Wilcoxon [R43], Holm [R36],
bootstrap [R33][R34], delta de Cliff [R17][R32] e IC de Wilson [R37]. A
literatura de medição do DNS cifrado [R29][R30][R31] mostrou o custo do DoH em
larga escala; o que faltava era medir na rede concreta de quem decide,
separando conexão nova de reaproveitada. A medição foi pensada como medição de
software no sentido de Zuse [R50].

## 3. Metodologia

### 3.1 Principais desafios

1. **Saber o que é o "resolvedor padrão".** Na rede coletada, o DHCP entrega
   8.8.8.8 e 1.1.1.1. Pela regra literal, o padrão seria o próprio Google.
   O grupo passou a usar o roteador, que atende na porta 53, guarda cache e
   encaminha aos públicos (R6-b). A comparação "padrão × público" passou a ser
   lida como "cache local × acesso direto".
2. **Detectar encaminhamento e interceptação.** O piloto mostrou que o
   resolvedor de uma rede pode só encaminhar ao Google, e um provedor pode
   interceptar a porta 53. Foi preciso um procedimento de validação por AS dos
   upstreams e `id.server` (seção 3.2), que no início da coleta deu um falso
   positivo de interceptação, corrigido no instrumento.
3. **Controlar o estado de cache.** Em domínios de terceiros, o TTL não diz se
   a resposta veio do cache. O desenho previa uma zona DNS do grupo com TTL
   conhecido (C1 e C2). A zona não foi registrada, e a Q2 ficou sem dados.
4. **Medir com uma pilha de cliente fixa.** O piloto mostrou que o Python do
   macOS negocia TLS 1.2 e encarece o DoT. O grupo fixou as versões e criou um
   verificador de ambiente que aborta a coleta.
5. **Tempo e pessoas.** O desenho previa 7 dias em três redes. Só um
   participante executou a S02, e a coleta de 7 dias foi interrompida depois
   de uma rodada (D14). A base final é uma coleta de ≈ 10 minutos (D13).
6. **Ética da carga.** O enunciado limita a 1 consulta por segundo por
   serviço. A coleta analisada teve picos de 10 por segundo; a regra foi
   implementada no coletor depois (R8).

### 3.2 Tomadas de decisão

| Decisão | Alternativas | Escolha e motivo |
| --- | --- | --- |
| Unidade de inferência | consulta × nome × janela de 6 h | **nome** no E-1 e **janela de 6 h** no E-2: as consultas de um mesmo nome não são independentes, e usá-las como unidade seria pseudorreplicação |
| Teste | t pareado × Wilcoxon | **Wilcoxon pareado bilateral** com Holm, Friedman global: a latência é assimétrica, com caudas de recursão |
| Direção | unilateral × bilateral | **bilateral, com o sinal exigido** (R1): os pilotos já tinham mostrado inversões |
| H-c2 ("poucos ms") | não rejeitar H₀ × equivalência | **margem de ±5 ms** fixada antes da análise (R2): não rejeitar H₀ não prova diferença pequena |
| Intervalos | bootstrap simples × por conglomerado | **por conglomerado**, 10.000 réplicas: reamostra unidades inteiras |
| DoH | por nome (`cloudflare-dns.com`) × por IP | **por IP**, para usar o mesmo endereço anycast nos três protocolos (limite declarado: VE4) |
| Padrão quando o DHCP entrega um público | o público × o roteador | **o roteador** (R6-b, D14), rede classificada como (b) |
| Sem zona DNS | adiar × modo B | **modo B**: só C3; H-b exploratória; E-2 num nome real |
| Base de dados | esperar a coleta de 7 dias × coleta curta | **coleta curta da rede-c** (D13), ratificada como final (D14), com o alcance declarado |
| Discrepantes | remover × sinalizar | **sinalizar e manter**; a sensibilidade S6 mostra o efeito de removê-los |

### 3.3 Etapas

| Sprint | Entregas | Responsável | Issues |
| --- | --- | --- | --- |
| **S01** | escolha do software e evidências; pergunta, hipóteses e GQM; pilotos; desenho e plano de análise; instrumentação | A (planejamento), B (desenho), C (instrumentação e análise) | #121 e demais da S01 **[Pendente: números]** |
| **S02** | protocolo experimental (#129); consistência metodológica (#130); ameaças à validade (#131); coleta (#132); base consolidada (#133); validação (#134); descritiva (#135); testes de hipótese (#136); gráficos e consolidação (#137) | pela D14, os três papéis foram executados pelo Participante C | #129–#137 |
| **S03** | revisão das sete categorias; ameaças e limitações; metodologia consolidada; evidências; reprodução; rascunho do relatório; impacto; conclusões; apresentação | A: Issues 01–03; B: 04–06; C: 07–09 | **[Pendente: números]** |

**Configuração do processo.** **[Pendente]** colunas do board (mínimo
Backlog → To Do → Doing → Review → Done), limite de WIP da coluna Doing e
justificativa, e captura de tela do board ao final do laboratório.

### 3.4 Ferramentas

| Ferramenta | Versão | Uso |
| --- | --- | --- |
| Python | 3.14.0 (coleta), 3.12 (CI) | coleta e análise |
| OpenSSL | 3.0.18 | TLS 1.3 do DoT e do DoH |
| dnspython (`[doh]`) | 2.9.2 | consultas Do53, DoT e DoH [R14] |
| httpx2 / h2 | 2.16.2 / 4.4.1 | cliente HTTP/2 do DoH |
| Biblioteca padrão do Python | — | toda a estatística, implementada pelo grupo e conferida contra o SciPy nos testes |
| Team Cymru IP-to-ASN | serviço público | AS dos upstreams na validação da rede [R41] |
| Tranco | lista `947L2` | sorteio dos 180 domínios para a coleta futura [R16][R40] |
| GitHub Actions | `testes.yml` | testes e reprodução dos resultados a cada push |
| GitHub Projects (v2) | — | processo **[Pendente: link]** |

Os scripts são todos do grupo (`Lab5/Sprint01/coleta/` e `Lab5/Sprint02/`); a
lista e o papel de cada um estão em [`Evidencias.md`](Evidencias.md), 3.4.

### 3.5 Tabela de métricas

| Pergunta | Métrica | Definição operacional | Unidade | Ferramenta / fonte |
| --- | --- | --- | --- | --- |
| Q1–Q4 | M1 Latência | do envio da consulta à resposta decodificada; com conexão nova, da abertura do socket, com os handshakes | ms | `time.perf_counter()` em `medidor.py` |
| Q1, Q4 | M2 Mediana e p95 | percentis 50 e 95 de M1 por tratamento; p95 só com ≥ 100 observações | ms | `analise.py` |
| Q1 | M3 Δ pareado | M1(1.1.1.1) − M1(comparador) no bloco (rodada × nome); mediana por nome; IC 95% por bootstrap por conglomerado | ms | `inferencia.py` |
| Q1 | M4 Tamanho de efeito | r = \|Z\|/√n do Wilcoxon; δ de Cliff sobre as medianas por nome | adim. | `inferencia.py` |
| Q1 | M5 Taxa de vitória | % de blocos em que o 1.1.1.1 é mais rápido por mais de 1 ms | % | `inferencia.py` |
| Q2 | M6 Checagem de cache | TTL retornado × TTL conhecido da zona do grupo | % | não executada (sem zona) |
| Q3 | M7 Custo do protocolo | M1(DoT ou DoH) − M1(Do53), conexão nova e reaproveitada, mesmo resolvedor, rodada e nome | ms | `inferencia.py` |
| Q4 | M8 Taxa de falhas | (timeouts + SERVFAIL + REFUSED + erros de transporte) ÷ consultas válidas; timeout de 2 s | % | `analise.py`, IC de Wilson |
| Q4 | M9 Dispersão | IQR e IQR ÷ mediana | ms, adim. | `analise.py` |
| Q4 | M10 Faixa horária | M2 e M8 por faixa de 6 h (UTC−3) | ms, % | sem dado (uma faixa) |
| covariável | M11 RTT | `connect` TCP à porta 443 (públicos) ou 53 (padrão), por rodada | ms | `coletor.py` |
| validação | M12 Reconexão | se a conexão reaproveitada precisou reabrir | booleano | `medidor.py` |

### 3.6 Inovações propostas pelo grupo

**[Pendente]** conferir com o enunciado do Lab05 quais itens ele já exige; o
enunciado não está no repositório. As candidatas abaixo não são pedidas por
nenhum documento da disciplina presente no repositório.

| # | Frente | O que foi feito | Por que importa | Onde aparece |
| --- | --- | --- | --- | --- |
| **I1** | (a) nova pergunta | **Q3 separando conexão nova de reaproveitada** no custo de DoT e DoH | a literatura mede o custo médio; a decisão real depende de o cliente manter a conexão | 4.2 (G3), 4.3, 5 |
| **I2** | (b) variáveis adicionais | **RTT de rede (M11), instância anycast (`id.server`) e handshakes TCP/TLS** como covariáveis | permitem perguntar se a diferença é do resolvedor ou da rota | 4.3 (S2, VI3, handshake TLS) |
| **I3** | (d) controle de ameaça | **validação de cada rede** em três classes (independente, encaminha, intercepta) | sem ela, o "padrão" ou o "1.1.1.1" medidos podem ser outro servidor | 3.1, 4.3 |
| **I4** | (d) método | **análises de sensibilidade S1–S6** e **margem de equivalência de 5 ms** pré-registradas | testam se a conclusão depende de uma escolha de análise | 4.3 (G5) |
| **I5** | (c) arquitetura | **cadeia de dados verificada**: manifesto SHA-256 do bruto, base validada determinística e CI que regenera cada resultado e compara com `diff` | qualquer número do relatório volta à linha do CSV bruto | [`Evidencias.md`](Evidencias.md), 6 |
| **I6** | (d) método | **verificação de conformidade** automática do dado contra o desenho (14 itens) | torna explícito o que o dado não cobre | 4.1 |

## 4. Resultados

### 4.1 Coleta de dados

| Item | Planejado | Coletado e analisado |
| --- | --- | --- |
| Redes | 3 | **1** (`rede-c`, Wi-Fi, Windows 11) |
| Período | 7 dias, 336 rodadas a cada 30 min | **24/11/2026, 14:15–14:25 (UTC−3)**: 60 rodadas a cada 10 s |
| Domínios (C3) | 180, em 3 estratos | **15**, escolhidos à mão (lista do piloto), cada um em 20 rodadas |
| Condições de cache | C1, C2, C3 | **só C3** (sem zona DNS) |
| Consultas | ≈ 64 mil por rede (modo B) | **1.500**: 900 no E-1 (3 resolvedores, Do53), 600 no E-2 (2 públicos × 5 condições, `google.com`) |
| Falhas e exclusões | — | **0** e **0** |
| Discrepantes | — | **75** latências sinalizadas (recursões de 100 a 300 ms), **mantidas** e testadas na sensibilidade S6 |

A verificação de conformidade achou **10 divergências** entre o dado e o
desenho, todas consequência da coleta curta: uma rede; 10 minutos; rodadas a
cada 10 s; 15 domínios; só C3; picos de 10 consultas por segundo; consultas
de um bloco até 1,8 s distantes; E-2 num nome só; versão HTTP e handshakes do
DoH não registrados; troca de ponto de presença não exercitada. Conformes:
blocos completos (300 no E-1 e 120 no E-2), ordem sorteada sem viés de
posição e ausência de dados que identifiquem a rede
([`conformidade_metodologica.md`](../Sprint02/resultados/conformidade_metodologica.md)).
A coleta de 7 dias foi iniciada em 28/11/2026 e interrompida depois de 1
rodada, que foi descartada (D14).

### 4.2 Visualização gráfica

**Q1 — Qual resolvedor responde mais rápido em Do53?**

![G1 — distribuição da latência no E-1](../Sprint02/resultados/graficos/g1_ecdf.svg)

**G1.** Distribuição acumulada da latência, 300 consultas por resolvedor.
Medianas: **padrão 3,4 ms**, **1.1.1.1 14,3 ms**, **8.8.8.8 16,5 ms**. As
curvas dos públicos se cruzam na cauda: p95 de 144,8 ms (1.1.1.1) contra
133,8 ms (8.8.8.8). Os ≈ 10% mais lentos são recursões.

**Q1 — A diferença entre 1.1.1.1 e 8.8.8.8 vale para todos os domínios?**

![G2 — Δ por nome](../Sprint02/resultados/graficos/g2_h-a_por_nome.svg)

**G2.** Mediana de Δ (1.1.1.1 − 8.8.8.8) por domínio, com o IQR. O 1.1.1.1
vence em **12 de 15** domínios. Perde em `postgresql.org` (+0,8 ms),
`sqlite.org` (+1,0 ms) e `gnu.org` (+59,7 ms, IQR de −29 a +139 ms).

**Q1 — A conclusão resiste às análises de sensibilidade?**

![G5 — sensibilidade da H-a](../Sprint02/resultados/graficos/g5_sensibilidade.svg)

**G5.** Δ (1.1.1.1 − 8.8.8.8) com IC 95% em cada cenário. Principal: **−2,0 ms
[−3,1; −1,2]**. Mantido sem discrepantes (S6: −1,7 ms). **Cai** sem as
consultas autoaquecidas (S1: −1,1 ms [−5,4; +1,3], p = 0,46) e com o RTT
descontado (S2: −0,7 ms [−2,0; +2,2], p = 0,93).

**Q3 — Quanto DoT e DoH acrescentam ao Do53?**

![G3 — custo do protocolo cifrado](../Sprint02/resultados/graficos/g3_custo_protocolo.svg)

**G3.** Δ (protocolo cifrado − Do53), em ms, com IC exploratório.

| Resolvedor | DoT nova | DoH nova | DoT reaproveitada | DoH reaproveitada |
| --- | --- | --- | --- | --- |
| 1.1.1.1 | **+57,0** | **+48,1** | −1,3 | +0,9 |
| 8.8.8.8 | **+114,3** | **+107,1** | −0,8 | +2,1 |

No DoT com conexão nova, o handshake TCP é igual nos dois (29 × 31 ms); o
handshake TLS leva **17 ms no 1.1.1.1 e 69 ms no 8.8.8.8**.

**Q4 — A latência é estável ao longo da coleta?**

![G4 — mediana por rodada](../Sprint02/resultados/graficos/g4_serie_rodadas.svg)

**G4.** Mediana por rodada. Os dois públicos ficam entre 12 e 20 ms em todas
as 60 rodadas, sem degrau. O padrão tem picos isolados quando o roteador não
tinha a resposta em cache. **Falhas: 0** em 600 consultas a cada público (IC
de Wilson [0%; 0,64%]) e 0 em 300 ao padrão ([0%; 1,26%]).

**Q2** não tem gráfico: sem a zona DNS do grupo, C1 e C2 não foram coletadas.

### 4.3 Discussão

**Testes.** O Friedman rejeita a igualdade dos três resolvedores (Q = 20,9,
gl = 2, p = 2,8 × 10⁻⁵), e os 15 domínios concordam bastante na ordem: padrão,
1.1.1.1, 8.8.8.8 (W de Kendall = 0,70).

| Comparação | Δ mediano | IC 95% | p (Holm) | r | δ de Cliff | Vitórias do 1.1.1.1 |
| --- | --- | --- | --- | --- | --- | --- |
| 1.1.1.1 − 8.8.8.8 | **−2,0 ms** (−12%) | [−3,1; −1,2] | 0,022 | 0,59 | +0,64 | 71% |
| 1.1.1.1 − padrão | **+10,4 ms** (+310%) | [+9,3; +11,4] | 0,0002 | 0,87 | −0,88 | 14% |

Em linguagem simples: o 1.1.1.1 ganha do 8.8.8.8 com muita regularidade, mas
por 2 ms. "Efeito grande" no r e no δ de Cliff quer dizer **consistência**, e
não diferença grande.

**Hipóteses informais × resultado.**

| Hipótese | Resultado | Por quê |
| --- | --- | --- |
| **H-a** | **Parcialmente confirmada** | sustentada pelo critério pré-registrado (p Holm = 0,022, sinal previsto), mas some sem as consultas que o próprio estudo aqueceu (S1) e com o RTT descontado (S2); tem o tamanho da diferença de RTT (30 × 32 ms) e da variação entre instâncias anycast (2,2 ms) |
| **H-b** | **Não testada** | sem C1 e C2; em C3 o padrão foi o mais rápido, compatível com a primeira metade da hipótese |
| **H-c** | **Confirmada como indício** | conexão nova: +48 a +114 ms, perdendo do Do53 em 239 de 240 pares; reaproveitada: −1,3 a +2,1 ms, dentro da margem de ±5 ms; exploratória, porque a unidade pré-registrada (janela de 6 h) tem um único valor |

**Impacto para usuários e empresas** ([`Impacto.md`](Impacto.md)). Com
premissas explícitas (1 a 2 resoluções no caminho crítico de uma página; 100 ms
como limite de percepção [R48]):

- trocar o 8.8.8.8 pelo 1.1.1.1 em Do53 economiza **2 a 4 ms por página**
  nesta rede, imperceptível. Somado sobre os ≈ 38 milhões de brasileiros
  atendidos pelo Google Public DNS (157 milhões de internautas [R44] × 24,1%
  [R8]), daria ≈ 21 mil horas por dia, mas como soma de fragmentos de
  milissegundos que ninguém percebe, e com limite inferior de zero (S2);
- com o DNS cifrado no navegador, que reaproveita a conexão [R46], o custo é
  **≈ 0** depois da primeira consulta;
- para clientes que reconectam com frequência, a escolha do resolvedor pesa
  **≈ 25 vezes mais** que em Do53: ≈ 57 ms por reconexão a favor do 1.1.1.1,
  nesta rede;
- um cache local no roteador economiza ≈ 10 ms por resolução em cache, mais do
  que trocar de resolvedor;
- 0 falhas em 10 minutos não distinguem os serviços; contra indisponibilidades
  como a de 2025 [R6], um secundário de outro operador é a proteção.

**Ameaças à validade** (Wohlin et al. [R18]; detalhes em
[`AmeacasAValidade.md`](AmeacasAValidade.md)).

*Conclusão.* A unidade de inferência do teste primário é o domínio, e havia
15. A H-a passou com p = 0,022, perto do limite, e o efeito é heterogêneo (o
1.1.1.1 perde em 3 de 15 domínios). Hipóteses, regras de decisão e
sensibilidades foram registradas antes da análise, e todos os números são
gerados por scripts versionados, mas a análise foi feita por quem coletou. O
E-2 é exploratório.

*Interna.* Blocos completos e ordem sorteada protegem a comparação contra
efeitos de ordem e de eventos externos. Três fatores, porém, se confundem com
o efeito do resolvedor: o aquecimento do cache pelas próprias rodadas, feitas a
cada 10 s (81% das consultas do E-1); a diferença de distância de rede; e a
troca de instância anycast (12 instâncias, troca em 56 de 59 passagens de
rodada). Por isso a diferença não é atribuída ao software do resolvedor.

*Construto.* Mede-se latência e falha no cliente, e não "qualidade":
privacidade, filtragem e concentração ficaram de fora. O "padrão" é o roteador
doméstico, e não um resolvedor de provedor. Sem zona própria, o estado de
cache não foi controlado. O custo do DNS cifrado foi medido em um domínio e um
cliente.

*Externa.* Uma rede doméstica em Wi-Fi, 10 minutos de uma tarde, IPv4,
registros A, instâncias de São Paulo. A vantagem de um resolvedor depende da
rota entre o provedor e os pontos de presença, e pode inverter em outra rede.

**O que as inovações acrescentaram.** As covariáveis (I2) e as sensibilidades
(I4) mudaram a leitura da H-a: sem elas, o relatório diria "o 1.1.1.1 é 12%
mais rápido"; com elas, diz que a diferença tem o tamanho da diferença de RTT
e da variação anycast e não pode ser atribuída ao resolvedor. A separação de
conexão nova e reaproveitada (I1) produziu o achado mais robusto do estudo. A
validação da rede (I3) mostrou que o "padrão" era um encaminhador, o que mudou
o sentido da comparação com ele. A conformidade (I6) deixou explícito o que o
dado não cobre.

## 5. Conclusão

Na rede estudada, o 1.1.1.1 respondeu em Do53 um pouco mais rápido que o
8.8.8.8, de forma consistente, mas por uma margem (2 ms) que não se percebe,
que não resiste às análises de sensibilidade e que não pode ser atribuída ao
resolvedor. A variabilidade relativa dos dois é praticamente a mesma, e na
cauda o 8.8.8.8 se saiu melhor. O resolvedor padrão, um roteador que guarda
cache, foi o mais rápido dos três, o que mostra o valor de um cache local, e
não a qualidade de um resolvedor. O achado mais firme está no DNS cifrado:
abrir a conexão custa de 48 a 114 ms, e reaproveitá-la custa praticamente nada.
É também onde a escolha do resolvedor pesa, por causa do handshake TLS (17 ×
69 ms). A Q2 ficou sem resposta, e a Q4 só pôde ser descrita.
([`Conclusoes.md`](Conclusoes.md).)

**Limitações.** Uma rede, ≈ 10 minutos, 15 domínios, só C3, um executor e um
cliente. A pesquisa é classificada como aplicada, explicativa na Q1 e
exploratória no resto, quantitativa, experimental, transversal com medidas
repetidas, experimento controlado de campo em um único local, com evidência
preliminar de alcance local (sete categorias revisadas, [`Metodologia.md`](Metodologia.md), 8).
A resposta não se estende a "redes de acesso brasileiras".

**Recomendações.**

1. **Usuário doméstico:** não trocar de resolvedor público esperando navegar
   mais rápido; ligar o DNS cifrado no navegador, que reaproveita a conexão.
2. **Administrador de rede pequena:** manter o roteador ou um encaminhador
   local como DNS dos aparelhos, apontando para o público escolhido, e
   configurar um secundário de outro operador.
3. **Quem desenvolve com DoH/DoT:** reaproveitar a conexão; medir o handshake
   dos provedores na rede dos usuários antes de escolher.

**O que faríamos diferente.** Executar o protocolo completo: 7 dias, rodadas a
cada 30 min, várias redes (inclusive no cabo e com o resolvedor do provedor como
padrão), os 180 domínios sorteados e uma zona DNS própria para responder à Q2.
O instrumento já está pronto para isso, com a cadência ética e a ordem por
bloco ([`Reproducao.md`](Reproducao.md), 5). Das inovações, valem expansão a
I1 (custo por estado da conexão, em mais clientes e sistemas) e a I2 (RTT e
instância **por consulta**, e não por rodada, para separar rota de servidor).

**Disponibilidade dos dados.** Dados brutos, bases, scripts, resultados e
testes estão no repositório. A CI regenera cada resultado a cada push
([`Evidencias.md`](Evidencias.md), [`Reproducao.md`](Reproducao.md)).

## 6. Informações ausentes ou pendentes

| # | O que falta | Seção | Quem |
| --- | --- | --- | --- |
| 1 | Nomes dos participantes A e B | capa | grupo |
| 2 | Link do GitHub Projects, colunas, limite de WIP e captura de tela do board | capa, 3.3, 3.4 | grupo |
| 3 | Números das issues da S01 e da S03 | 3.3 | grupo |
| 4 | Enunciado do Lab05, para separar os 70% das inovações (30%) | 3.6 | grupo |
| 5 | Material da Aula 8, para conferir os nomes dos níveis das sete categorias (D10) | 3, 5 | grupo |
| 6 | Ciência do professor sobre a D14 (uma rede, 10 minutos) | 4.1 | grupo |
| 7 | Data de entrega | capa | grupo |
| 8 | Conversão para o modelo `.docx` da disciplina, se exigida | — | B |

## 7. Referências

- **[R1]** CLOUDFLARE. *1.1.1.1 — Cloudflare 1.1.1.1 docs*. Disponível em: https://developers.cloudflare.com/1.1.1.1/. Acesso em: 18/11/2026.
- **[R3]** PRINCE, Matthew. *Announcing 1.1.1.1: the fastest, privacy-first consumer DNS service*. Cloudflare Blog, 01/04/2018. Disponível em: https://blog.cloudflare.com/announcing-1111/.
- **[R4]** CLOUDFLARE. *Encryption — 1.1.1.1 docs*. Disponível em: https://developers.cloudflare.com/1.1.1.1/encryption/. Acesso em: 18/11/2026.
- **[R6]** CLOUDFLARE. *Cloudflare 1.1.1.1 incident on July 14, 2025*. Cloudflare Blog, 15/07/2025. Disponível em: https://blog.cloudflare.com/cloudflare-1-1-1-1-incident-on-july-14-2025.
- **[R7]** BELSON, David; GERHART, Hannes. *Some TXT about, and A PTR to, new DNS insights on Cloudflare Radar*. Cloudflare Blog, 27/02/2025. Disponível em: https://blog.cloudflare.com/new-dns-section-on-cloudflare-radar/.
- **[R8]** APNIC LABS. *Use of DNS Resolvers for Brazil (BR)*. Série diária, valor de 16/11/2026. Disponível em: https://stats.labs.apnic.net/rvrs/BR.
- **[R13]** PERFOPS. *DNSPerf — DNS Resolvers*. Disponível em: https://www.dnsperf.com/#!dns-resolvers.
- **[R14]** DNSPYTHON CONTRIBUTORS. *dnspython — DNS Query Support*. Disponível em: https://dnspython.readthedocs.io/en/stable/query.html.
- **[R15]** BASILI, Victor R.; CALDIERA, Gianluigi; ROMBACH, H. Dieter. The Goal Question Metric Approach. In: MARCINIAK, John J. (ed.). *Encyclopedia of Software Engineering*. New York: John Wiley & Sons, 1994. v. 1, p. 528–532.
- **[R16]** LE POCHAT, Victor et al. Tranco: A Research-Oriented Top Sites Ranking Hardened Against Manipulation. In: *Proceedings of the 2019 Network and Distributed System Security Symposium (NDSS)*. San Diego, 2019.
- **[R17]** CLIFF, Norman. Dominance statistics: Ordinal analyses to answer ordinal questions. *Psychological Bulletin*, v. 114, n. 3, p. 494–509, 1993.
- **[R18]** WOHLIN, Claes et al. *Experimentation in Software Engineering*. Berlin: Springer, 2012.
- **[R22]** HU, Z. et al. *RFC 7858: Specification for DNS over Transport Layer Security (TLS)*. IETF, maio 2016.
- **[R23]** HOFFMAN, P.; McMANUS, P. *RFC 8484: DNS Queries over HTTPS (DoH)*. IETF, out. 2018.
- **[R24]** RESCORLA, E. *RFC 8446: The Transport Layer Security (TLS) Protocol Version 1.3*. IETF, ago. 2018.
- **[R29]** BÖTTGER, Timm et al. An Empirical Study of the Cost of DNS-over-HTTPS. In: *Proceedings of the Internet Measurement Conference (IMC '19)*. Amsterdam: ACM, 2019.
- **[R30]** HOUNSEL, Austin et al. Comparing the Effects of DNS, DoT, and DoH on Web Performance. In: *Proceedings of The Web Conference 2020 (WWW '20)*. Taipei: ACM, 2020.
- **[R31]** LU, Chaoyi et al. An End-to-End, Large-Scale Measurement of DNS-over-Encryption: How Far Have We Come? In: *Proceedings of the Internet Measurement Conference (IMC '19)*. Amsterdam: ACM, 2019. p. 22–35.
- **[R32]** ROMANO, Jeanine et al. Appropriate statistics for ordinal level data: Should we really be using t-test and Cohen's d for evaluating group differences on the NSSE and other surveys? In: *Annual Meeting of the Florida Association of Institutional Research*, 2006.
- **[R33]** EFRON, Bradley; TIBSHIRANI, Robert J. *An Introduction to the Bootstrap*. New York: Chapman & Hall, 1993.
- **[R34]** DAVISON, A. C.; HINKLEY, D. V. *Bootstrap Methods and their Application*. Cambridge: Cambridge University Press, 1997.
- **[R35]** FRIEDMAN, Milton. The use of ranks to avoid the assumption of normality implicit in the analysis of variance. *Journal of the American Statistical Association*, v. 32, n. 200, p. 675–701, 1937.
- **[R36]** HOLM, Sture. A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, v. 6, n. 2, p. 65–70, 1979.
- **[R37]** WILSON, Edwin B. Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association*, v. 22, n. 158, p. 209–212, 1927.
- **[R38]** KITCHENHAM, Barbara. *Procedures for Performing Systematic Reviews*. Keele University Technical Report TR/SE-0401, 2004.
- **[R39]** PRODANOV, Cleber Cristiano; FREITAS, Ernani Cesar de. *Metodologia do trabalho científico: métodos e técnicas da pesquisa e do trabalho acadêmico*. 2. ed. Novo Hamburgo: Feevale, 2013.
- **[R40]** TRANCO. *Methodology*. Disponível em: https://tranco-list.eu/methodology.
- **[R41]** TEAM CYMRU. *IP to ASN Mapping Service*. Disponível em: https://www.team-cymru.com/ip-asn-mapping.
- **[R43]** WILCOXON, Frank. Individual comparisons by ranking methods. *Biometrics Bulletin*, v. 1, n. 6, p. 80–83, 1945.
- **[R44]** NIC.br; CETIC.BR. *TIC Domicílios 2025 — resumo executivo*. São Paulo: Comitê Gestor da Internet no Brasil, 2026. Disponível em: https://www.cetic.br/media/docs/publicacoes/2/pt-br/20260511173151/tic_domicilios_2025_resumoexecutivo%20pt.pdf. Acesso em: 28/11/2026.
- **[R46]** THE CHROMIUM PROJECTS. *DNS over HTTPS (aka DoH)*. Disponível em: https://www.chromium.org/developers/dns-over-https. Acesso em: 28/11/2026.
- **[R48]** NIELSEN, Jakob. *Usability Engineering*. San Francisco: Morgan Kaufmann, 1993.
- **[R50]** ZUSE, Horst. *A framework of software measurement*. Berlin: Walter de Gruyter, 2013.
- **[R51]** Vídeo indicado no template da disciplina. Disponível em: https://www.youtube.com/shorts/YwnaeO95AN8. **[Pendente]** título e autor.

As referências do levantamento completo (R1–R43) estão em
[`PlanejamentoEPesquisa.md`](PlanejamentoEPesquisa.md), seção 12, e as do
impacto (R44–R49), em [`Impacto.md`](Impacto.md). Datas de acesso: 18/11/2026
(R1–R43) e 28/11/2026 (R44–R51).
