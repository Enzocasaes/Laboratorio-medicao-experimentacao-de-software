> **Versão em Markdown do relatório.** A versão de entrega é
> [`Relatorio_Lab05_entrega.docx`](Relatorio_Lab05_entrega.docx); este arquivo
> reproduz o mesmo texto, gerado a partir dele, com as figuras apontando para os
> SVG gerados por `Lab5/Sprint02/graficos.py`.

# Relatório de Laboratório — Lab05

Laboratório de Experimentação de Software — Lab05: Desempenho e confiabilidade do resolvedor DNS público 1.1.1.1

*Experimento controlado de campo, em blocos aleatorizados, que compara a latência e as falhas do 1.1.1.1 (Cloudflare) com as do 8.8.8.8 (Google) e do resolvedor padrão da rede, em DNS tradicional (Do53), DNS over TLS e DNS over HTTPS.*

| Campo | Valor |
| --- | --- |
| **Curso** | Engenharia de Software |
| **Disciplina** | Laboratório de Experimentação de Software |
| **Turno / Período** | Noite / 6º |
| **Professor(a)** | Danilo Maia |
| **Laboratório** | Lab05 — Experimento com software em operação: o resolvedor DNS público 1.1.1.1 |
| **Grupo (trio)** | Enzo Casaes Figueiró · Leonardo de Freitas Viana · Cauê Moraes |
| **Link do repositório / GitHub Projects** | Repositório: https://github.com/Enzocasaes/Laboratorio-medicao-experimentacao-de-software (pasta Lab5) · GitHub Projects: https://github.com/users/Enzocasaes/projects/2 |
| **Data de entrega** | 03/12/2026 |

## 1. Introdução

Toda vez que um aparelho acessa um nome como `www.exemplo.com.br`, um resolvedor DNS traduz esse nome para um endereço IP. Em geral essa tarefa fica com o resolvedor do provedor ou do roteador, mas qualquer usuário ou administrador pode configurar um resolvedor público no lugar. O **1.1.1.1**, da Cloudflare, se apresenta como o resolvedor público mais rápido [6], com base em um ranking medido a partir de pontos de monitoramento espalhados pelo mundo [24]. A latência que um usuário brasileiro percebe, porém, depende da distância até o ponto de presença anycast mais próximo, da rota do provedor e do estado do cache — e nada disso aparece no ranking.

A escolha tem peso prático. Em 16/11/2026, 7,5% dos usuários brasileiros amostrados pelo APNIC Labs tinham consultas atendidas pelo 1.1.1.1, e 24,1% pelo Google Public DNS [1]. Além disso, a difusão do DNS cifrado — DNS over TLS (DoT) e DNS over HTTPS (DoH) — acrescentou handshakes TCP e TLS ao estabelecimento de cada conexão com o resolvedor [13][17][27]. O Lab05 transforma essa decisão cotidiana em um experimento controlado de campo sobre um software em operação, medido do lado de quem o usa.

**Questão de pesquisa (RQ).** Na rede de acesso doméstica avaliada pelo grupo (rede-c), o resolvedor público 1.1.1.1 resolve nomes **mais rápido e com menor variabilidade** do que o Google Public DNS (8.8.8.8) e o resolvedor padrão da rede? Quanto de latência os protocolos cifrados (DoT e DoH) acrescentam em relação ao DNS tradicional (Do53), com conexão nova e com conexão reaproveitada?

**Escopo da RQ.** Na versão registrada antes da coleta, a RQ se referia às “redes de acesso brasileiras usadas pelo grupo”, no plural, e o desenho previa mais de uma rede. A coleta executada e analisada cobre **uma única rede doméstica (rede-c)**, e por isso a RQ foi reescrita acima com o escopo efetivamente observado. As respostas deste relatório valem para esse ambiente e não devem ser lidas como representativas das redes de acesso brasileiras em geral.

Pelo método GQM (Goal-Question-Metric) [2], a RQ se desdobra em quatro perguntas operacionais:

- **Q1** — Qual a latência Do53 do 1.1.1.1, do 8.8.8.8 e do resolvedor padrão, no estado natural de cache?
- **Q2** — Como essa comparação muda com o estado de cache (sem cache, cache quente, cache natural)?
- **Q3** — Quanto DoT e DoH acrescentam ao Do53, com conexão nova e com conexão reaproveitada?
- **Q4** — Qual a taxa de falhas e a estabilidade de cada resolvedor ao longo da coleta?

**Hipóteses informais, registradas antes da coleta:**

- **H-a:** em Do53, o 1.1.1.1 é mais rápido que o 8.8.8.8 (a alegação do operador).
- **H-b:** o resolvedor padrão da rede é o mais rápido quando a resposta está em cache, por estar mais perto, e perde a vantagem quando precisa de recursão.
- **H-c:** com conexão nova, DoT e DoH custam dezenas de milissegundos a mais que o Do53; com conexão reaproveitada, poucos milissegundos.

**Contribuições próprias do grupo** (detalhadas na seção 3.6): a separação entre conexão nova e reaproveitada no custo do DNS cifrado; o tempo de ida e volta de rede (RTT), a instância anycast e os handshakes do DoT como covariáveis; um procedimento de validação da rede quanto a encaminhamento e interceptação da porta 53, aplicado à única rede coletada (rede-c); as análises de sensibilidade com margem de equivalência pré-registrada; e uma cadeia de dados verificada pela integração contínua (CI), do CSV bruto ao gráfico, com verificação automática de conformidade do dado contra o desenho.

## 2. Contexto

**Contexto acadêmico.** O Lab05 é o último laboratório da disciplina e reúne o ferramental dos anteriores: a mineração e o tratamento de dados (Lab01 e Lab03), a comparação de tratamentos com teste pareado de Wilcoxon (Lab02) e a leitura crítica de testes de hipótese por simulação (Lab04). Aqui esse ferramental é aplicado a um **software em operação** escolhido pelo grupo, num experimento controlado de campo: o grupo manipula os tratamentos (resolvedor e protocolo) e mede o efeito no cliente. O trabalho foi organizado em três sprints: S01, planejamento, pilotos e instrumentação; S02, protocolo, coleta e análise; S03, consolidação, impacto, conclusões e relatório.

**O objeto de estudo.** O 1.1.1.1 é um resolvedor DNS recursivo público, lançado em 01/04/2018 [25], que atende em Do53 (porta 53), DoT (porta 853) e DoH (porta 443) [6][8] e declara uma média de 1,9 trilhão de consultas por dia [3]. Trata-se de um serviço real e de alto impacto: em 14/07/2025, uma falha de configuração deixou o serviço indisponível por 62 minutos para a maioria dos usuários [7]. O que se mede neste laboratório é o **tempo de resolução no cliente**, do envio da consulta à resposta decodificada, e o **resultado** de cada consulta (sucesso ou tipo de falha). Os comparadores são o Google Public DNS (8.8.8.8), principal concorrente no Brasil, e o resolvedor padrão da rede.

**Base conceitual.** O objetivo segue o GQM de Basili, Caldiera e Rombach [2] e o modelo de escopo de experimentos de Wohlin et al. [34], que também fornece a classificação das ameaças à validade. A classificação da pesquisa usa Prodanov e Freitas [26] e a hierarquia de evidências de Kitchenham [18]. A estatística é não paramétrica, porque a latência é assimétrica e tem cauda longa: Friedman [12], Wilcoxon pareado [32], correção de Holm [14], bootstrap [11][9], delta de Cliff [5][28] e intervalo de Wilson [33]. A literatura de medição do DNS cifrado [4][15][21] mostrou o custo do DoH em larga escala; o que faltava era medi-lo na rede concreta de quem decide, separando conexão nova de reaproveitada. A medição foi pensada como medição de software no sentido de Zuse [35]: um atributo externo (desempenho percebido) definido operacionalmente e medido de forma repetível.

**Objetivo (GQM).** Analisar o serviço público de resolução DNS 1.1.1.1, *com o propósito de* avaliá-lo e compará-lo, *com respeito a* desempenho (latência) e confiabilidade (falhas e estabilidade), *do ponto de vista de* usuários e administradores de rede que escolhem qual resolvedor configurar, *no contexto de* uma rede de acesso doméstica brasileira (rede-c, a única coletada), comparado com o 8.8.8.8 e com o resolvedor padrão, em Do53, DoT e DoH.

## 3. Metodologia

### 3.1 Principais Desafios

- **Definir o que é o “resolvedor padrão”.** Na rede coletada, o DHCP entrega 8.8.8.8 e 1.1.1.1 — pela regra literal, o “padrão” seria o próprio Google. O grupo passou a usar o roteador da rede (`192.168.1.1`), que atende na porta 53, guarda cache e encaminha aos públicos (regra R6-b). Com isso, a comparação “padrão × público” passou a ser lida como **“cache local × acesso direto”**.
- **Detectar encaminhamento e interceptação.** O piloto mostrou que o resolvedor de uma rede pode apenas encaminhar ao Google, e que um provedor pode interceptar a porta 53. Foi preciso criar um procedimento de validação da rede, pelo sistema autônomo (AS) dos upstreams (Team Cymru [29]) e pelo `id.server` do 1.1.1.1. No início da coleta, esse procedimento acusou uma interceptação que não existia (o AS do 1.1.1.1 veio vazio); o instrumento foi corrigido, e a ficha refeita classificou a rede como “padrão que encaminha a um público”, sem interceptação.
- **Controlar o estado de cache.** Em domínios de terceiros, o tempo de vida (TTL) retornado não diz se a resposta veio do cache. O desenho previa uma zona DNS do grupo com TTL conhecido para produzir as condições sem cache (C1) e com cache quente (C2). A zona não foi registrada, e a Q2 ficou sem dados.
- **Medir com uma pilha de cliente fixa.** O piloto mostrou que o Python do macOS negociava TLS 1.2 e encarecia o DoT. O grupo fixou as versões (Python, OpenSSL, dnspython, httpx) e criou um verificador de ambiente que aborta a coleta se algo divergir.
- **Ética da carga.** O limite combinado era de 1 consulta por segundo por serviço. A coleta analisada teve picos de 10 consultas por segundo a cada resolvedor público. Os valores foram mantidos como coletados: a divergência está registrada na verificação de conformidade (seção 4.1) e discutida como ameaça à validade interna (seção 4.3). A cadência foi corrigida no coletor depois da coleta (R8); por isso, o coletor atual não reproduz exatamente as condições do lote analisado.

### 3.2 Tomadas de Decisão

As decisões abaixo foram registradas no protocolo experimental antes da análise; a coluna da direita traz o trade-off que justificou cada uma.

*Tabela 1 — Decisões metodológicas e justificativas*

| Decisão | Alternativas | Escolha e justificativa |
| --- | --- | --- |
| Unidade de inferência | consulta × nome × janela de 6 h | **Nome** no E-1 e **janela de 6 h** no E-2. As 20 consultas de um mesmo nome não são independentes; usá-las como unidade seria pseudorreplicação. |
| Teste principal | t pareado × Wilcoxon pareado | **Wilcoxon pareado bilateral** com correção de Holm e **Friedman** como teste global: a latência é assimétrica, com caudas de recursão. |
| Direção do teste | unilateral × bilateral | **Bilateral, exigindo o sinal previsto** (regra R1): os pilotos já tinham mostrado inversões em alguns domínios. |
| Afirmação “poucos ms” (H-c2) | não rejeitar H₀ × equivalência | **Margem de equivalência de ±5 ms** fixada antes da análise (R2): não rejeitar H₀ não prova que a diferença é pequena. |
| Intervalos de confiança | bootstrap simples × por conglomerado | **Bootstrap por conglomerado**, 10.000 réplicas, semente fixa: reamostra unidades inteiras (nomes ou rodadas). |
| DoH | por nome (`cloudflare-dns.com`) × por IP | **Por IP**, para usar o mesmo endereço anycast nos três protocolos e isolar o efeito do protocolo. |
| Resolvedor padrão | o público entregue pelo DHCP × o roteador | **O roteador** (R6-b): a rede foi classificada como “padrão que encaminha a um público”. |
| Sem zona DNS própria | adiar a coleta × modo B | **Modo B**: só cache natural (C3); H-b passa a exploratória; E-2 num nome real (`google.com`). |
| Valores discrepantes | remover × sinalizar | **Sinalizar e manter**; a análise de sensibilidade S6 mostra o efeito de removê-los. |
| Resolução no cliente | via sistema operacional × direto ao IP | **Direto ao IP do resolvedor**, sem o cache do sistema operacional, para medir o serviço e não o cache local da máquina. |

### 3.3 Etapas

O laboratório foi organizado em três sprints no GitHub Projects, cada uma com uma issue agregadora (#118, #128 e #138) e sub-issues atribuídas aos integrantes. Os responsáveis abaixo correspondem aos *assignees* das issues no board. As issues #119 e #120 foram fechadas como concluídas, mas o PR #126, que trazia o desenho metodológico, foi fechado sem merge. As sub-issues da S03 (#139 a #146) foram fechadas como concluídas em 28/11/2026, e suas entregas foram integradas juntas pelo PR #155, com merge na mesma data. A issue agregadora da S03 (#138), porém, continuava aberta, na coluna In progress, na data de revisão deste relatório (02/12/2026); o estado é registrado aqui tal como consta no repositório.

*Tabela 2 — Entregas por sprint, responsáveis (assignees) e issues*

| Sprint | Entrega | Responsável | Issue / PR |
| --- | --- | --- | --- |
| S01 (#118) | Planejamento da pesquisa: escolha do software, evidências, pergunta e hipóteses | Enzo Casaes Figueiró | #123 |
| S01 (#118) | Modelo GQM | Enzo Casaes Figueiró | #125 |
| S01 (#118) | Validação das sete categorias de pesquisa | Cauê Moraes | #119 (PR #126 fechado sem merge) |
| S01 (#118) | Desenho metodológico e plano experimental | Cauê Moraes | #120 (PR #126 fechado sem merge) |
| S01 (#118) | Instrumentação e scripts de coleta (pilotos) | Leonardo de Freitas Viana | #121 (PR #127) |
| S01 (#118) | Métricas e plano estatístico | Leonardo de Freitas Viana | #122 (PR #127) |
| S02 (#128) | Revisão e consolidação do protocolo experimental | Enzo Casaes Figueiró | #129 (PR #148) |
| S02 (#128) | Execução da coleta das medições DNS | Enzo Casaes Figueiró | #132 (PR #149) |
| S02 (#128) | Organização e versionamento da base experimental | Enzo Casaes Figueiró | #133 (PR #150) |
| S02 (#128) | Validação da qualidade e integridade da coleta | Enzo Casaes Figueiró | #134 (PR #151, #152) |
| S02 (#128) | Consistência metodológica dos dados coletados | Cauê Moraes | #130 (PR #154) |
| S02 (#128) | Ameaças à validade do experimento | Cauê Moraes | #131 (PR #154) |
| S02 (#128) | Estatística descritiva | Cauê Moraes | #135 (PR #154) |
| S02 (#128) | Testes de hipótese e tamanho do efeito | Leonardo de Freitas Viana | #136 (PR #153) |
| S02 (#128) | Visualizações e consolidação dos resultados | Leonardo de Freitas Viana | #137 (PR #153) |
| S03 (#138) | Revisão e justificativa das sete categorias | Enzo Casaes Figueiró | #139 |
| S03 (#138) | Limitações e ameaças à validade consolidadas | Enzo Casaes Figueiró | #140 |
| S03 (#138) | Metodologia e desenho experimental para o documento final | Enzo Casaes Figueiró | #141 |
| S03 (#138) | Dados e evidências da execução experimental | Cauê Moraes | #142 |
| S03 (#138) | Documentação técnica e reprodução do experimento | Cauê Moraes | #143 |
| S03 (#138) | Estrutura e rascunho do documento final | Cauê Moraes | #144 |
| S03 (#138) | Impacto dos resultados para usuários e empresas | Leonardo de Freitas Viana | #145 |
| S03 (#138) | Conclusões e resposta à pergunta de pesquisa | Leonardo de Freitas Viana | #146 |

**S01 — planejamento e instrumentação.** Escolha do 1.1.1.1 com evidências de que é real, está em operação e tem alto impacto; pergunta, hipóteses e GQM; dois pilotos; desenho em blocos aleatorizados; coletor em Python com Do53, DoT e DoH. **S02 — execução e análise.** Protocolo consolidado com regras de decisão pré-registradas; coleta da rede-c; base consolidada com manifesto SHA-256; validação; descritiva, inferência, sensibilidades e gráficos. **S03 — consolidação.** Metodologia final, evidências, guia de reprodução, impacto, conclusões e este relatório.

#### Configuração do processo

O board do grupo (GitHub Projects v2, visão “kanban”) tem cinco colunas: **Backlog → To do → In progress → Review → Done**. A coluna In progress cumpre o papel da coluna Doing. Cada entrega é uma issue com *assignee*, ligada à issue agregadora da sprint, e é integrada por pull request antes de ir para Done. As exceções são as issues #119 e #120 (PR #126 não integrado) e as entregas da S03, integradas juntas pelo PR #155; a agregadora #138 segue aberta (Figura 1).

**Limite de WIP (trabalho em andamento) da coluna In progress: 3 issues.** O limite equivale a uma issue em andamento por integrante do trio: cada pessoa conclui ou passa para Review o que começou antes de puxar uma nova entrega. Isso evita trabalho parado pela metade e deixa visível no board, a qualquer momento, quem está fazendo o quê — importante num laboratório em que a coleta, a validação e a análise dependem umas das outras. O limite está configurado no próprio board, que exibe a ocupação da coluna (1/3 no print abaixo).

![](figuras/board_kanban.png)

*Figura 1 — Quadro Kanban do grupo (GitHub Projects) ao final do Lab05: Backlog e To do vazios, a issue agregadora da S03 (#138) em In progress (WIP 1/3), Review vazia e 91 itens em Done, entre eles as entregas da S02 e da S03. Board: https://github.com/users/Enzocasaes/projects/2.*

### 3.4 Ferramentas

*Tabela 3 — Ferramentas utilizadas*

| Ferramenta | Versão | Uso |
| --- | --- | --- |
| Python | 3.14.0 (coleta); 3.12 (CI) | coleta, consolidação, validação e análise |
| OpenSSL | 3.0.18 | TLS 1.3 do DoT e do DoH |
| dnspython (`[doh]`) | 2.9.2 | consultas Do53, DoT e DoH [10] |
| httpx2 / h2 | 2.16.2 / 4.4.1 | cliente HTTP/2 do DoH |
| Biblioteca padrão do Python | — | toda a estatística (Friedman, Wilcoxon exato, Holm, bootstrap, Cliff, Wilson), implementada pelo grupo e conferida contra o SciPy nos testes; gráficos em SVG sem dependências |
| Team Cymru IP-to-ASN | serviço público | AS dos upstreams na validação da rede [29] |
| GitHub Actions | `testes.yml` | testes automatizados e regeneração dos resultados a cada push, comparados com `diff` |
| Git, GitHub e GitHub Projects (v2) | — | versionamento, pull requests e processo: https://github.com/Enzocasaes/Laboratorio-medicao-experimentacao-de-software (pasta `Lab5`) · https://github.com/users/Enzocasaes/projects/2 |

Todos os scripts são do próprio grupo: `Lab5/Sprint01/coleta/` (`ambiente.py`, `validar_rede.py`, `coletor.py`, `medidor.py`, `analise.py`, `estatistica.py`) e `Lab5/Sprint02/` (`consolidar_base.py`, `validar_base.py`, `descritiva.py`, `inferencia.py`, `conformidade.py`, `graficos.py`).

### 3.5 Tabela de Métricas

*Tabela 4 — Variáveis do experimento*

| Tipo | Variável | Níveis ou unidade |
| --- | --- | --- |
| Independente (principal) | Resolvedor | 1.1.1.1 · 8.8.8.8 · padrão (roteador) |
| Independente | Protocolo | Do53 · DoT · DoH |
| Independente | Estado da conexão | única (Do53) · nova · reaproveitada |
| Independente | Condição de cache | C1 · C2 · C3 (executada: só **C3**) |
| Dependente | Latência (M1) | ms |
| Dependente | Resultado (M8) | NOERROR · timeout · SERVFAIL · REFUSED · erro de transporte |
| Bloco | Rodada × nome | rede-c; 60 rodadas; 15 nomes |
| Covariáveis | RTT (M11); instância do 1.1.1.1 (`id.server`); TTL retornado; tempo desde a última consulta ao mesmo par; handshakes TCP e TLS | ms, texto, s; handshakes só no DoT |
| Controle | Pilha do cliente | Python 3.14.0 · OpenSSL 3.0.18 · dnspython 2.9.2 · httpx2 2.16.2, fixadas |

*Tabela 5 — Perguntas, métricas e definições operacionais*

| Pergunta | Métrica | Definição operacional | Unidade | Ferramenta / fonte |
| --- | --- | --- | --- | --- |
| Q1–Q4 | M1 Latência | do envio da consulta à resposta decodificada; com conexão nova, desde a abertura do socket, incluindo os handshakes | ms | `time.perf_counter()` em `medidor.py` |
| Q1, Q4 | M2 Mediana e p95 | percentis 50 e 95 de M1 por tratamento; p95 só com ≥ 100 observações | ms | `analise.py` |
| Q1 | M3 Δ pareado | M1(1.1.1.1) − M1(comparador) no bloco (rodada × nome); mediana por nome; IC 95% por bootstrap por conglomerado | ms | `inferencia.py` |
| Q1 | M4 Tamanho de efeito | r = \|Z\|/√n do Wilcoxon; δ de Cliff sobre as medianas por nome | adim. | `inferencia.py` |
| Q1 | M5 Taxa de vitória | % de blocos em que o 1.1.1.1 é mais rápido por mais de 1 ms | % | `inferencia.py` |
| Q2 | M6 Checagem de cache | TTL retornado × TTL conhecido da zona do grupo | % | não executada (sem zona) |
| Q3 | M7 Custo do protocolo | M1(DoT ou DoH) − M1(Do53), com conexão nova e reaproveitada, mesmo resolvedor, rodada e nome | ms | `inferencia.py` |
| Q4 | M8 Taxa de falhas | (timeouts + SERVFAIL + REFUSED + erros de transporte) ÷ consultas válidas; timeout de 2 s; IC de Wilson | % | `analise.py` |
| Q4 | M9 Dispersão | IQR (intervalo interquartil) e IQR ÷ mediana | ms; adim. | `analise.py` |
| Q4 | M10 Faixa horária | M2 e M8 por faixa de 6 h (UTC−3) | ms; % | sem dado (uma faixa) |
| Covariável | M11 RTT | `connect` TCP à porta 443 (públicos) ou 53 (padrão), uma vez por rodada | ms | `coletor.py` |
| Validação | M12 Reconexão | se a conexão “reaproveitada” precisou ser reaberta | booleano | `medidor.py` |

**Tratamentos.** 1.1.1.1 (`1.1.1.1:53`; DoT em `:853` com SNI `cloudflare-dns.com`; DoH por POST em `https://1.1.1.1/dns-query`, HTTP/2), 8.8.8.8 (idem, SNI `dns.google`) e o resolvedor padrão (roteador, porta 53, só Do53). Configuração comum: consulta do tipo A, EDNS0 com 1.232 bytes, timeout de 2 s sem nova tentativa, TLS 1.3, IPv4.

**Sub-experimentos.**  **E-1** (Q1): 3 resolvedores × Do53, 5 domínios por rodada em rodízio entre 3 subconjuntos dos 15 domínios — 15 consultas por rodada. **E-2** (Q3): 2 públicos × {Do53, DoT nova, DoT reaproveitada, DoH nova, DoH reaproveitada} sobre `google.com` — 10 consultas por rodada. Em cada rodada, a ordem das 25 consultas é sorteada (blocos completos aleatorizados, semente registrada no log).

### 3.6 Inovações Propostas pelo Grupo (30% da nota)

As contribuições abaixo vão além da comparação de latência entre resolvedores e foram decisivas para a leitura dos resultados.

*Tabela 6 — Inovações propostas pelo grupo*

| # | Frente | O que foi feito | Por que importa | Onde aparece |
| --- | --- | --- | --- | --- |
| I1 | (a) nova pergunta | **Q3 separando conexão nova de reaproveitada** no custo de DoT e DoH | a literatura mede o custo médio; a decisão real depende de o cliente manter a conexão aberta | 4.2 (Figura 5), 4.3, 5 |
| I2 | (b) variáveis adicionais | **RTT de rede (M11), instância anycast** (`id.server`) **e handshakes TCP/TLS do DoT** como covariáveis; no DoH o coletor deste lote não registrou os handshakes | permitem perguntar se a diferença é do resolvedor ou da rota | 4.2 (Figuras 4 e 5), 4.3 |
| I3 | (d) controle de ameaça | **Validação da rede** em três classes (independente, encaminha a um público, intercepta a porta 53), aplicada à única rede coletada (rede-c) | sem ela, o “padrão” ou o “1.1.1.1” medidos podem ser outro servidor | 3.1, 4.3 |
| I4 | (d) método | **Análises de sensibilidade S1–S6** e **margem de equivalência de ±5 ms**, pré-registradas | testam se a conclusão depende de uma escolha de análise | 4.2 (Figura 4), 4.3 |
| I5 | (c) arquitetura | **Cadeia de dados verificada**: manifesto SHA-256 do bruto, base validada determinística e CI que regenera cada resultado e o compara com `diff` | qualquer número do relatório volta à linha do CSV bruto | 4.1 |
| I6 | (d) método | **Verificação automática de conformidade** do dado coletado contra o desenho (14 itens) | torna explícito, de forma auditável, o que o dado não cobre | 4.1 |

## 4. Resultados

### 4.1 Coleta de Dados

*Tabela 7 — Coleta executada e analisada*

| Item | Coletado e analisado |
| --- | --- |
| Rede | **1** (`rede-c`: rede doméstica, Wi-Fi, Windows 11) |
| Período | **24/11/2026, das 14:15:38 às 14:25:29 (UTC−3)**, cerca de 10 minutos |
| Rodadas | **60**, a cada 10 s |
| Domínios (C3) | **15**, escolhidos à mão (lista do piloto), em 3 subconjuntos de 5 em rodízio; cada um em 20 rodadas |
| Condições de cache | **só C3** (cache natural; sem zona DNS) |
| Consultas | **1.500**: 900 no E-1 (3 resolvedores, Do53) e 600 no E-2 (2 públicos × 5 condições, `google.com`) |
| Falhas e exclusões | **0** falhas e **0** exclusões |
| Discrepantes | **75** latências sinalizadas como discrepantes (60 no E-1 e 15 no E-2; de 57 a 915 ms), **mantidas**; a sensibilidade S6 retira as 60 do E-1 (restam 840 consultas) |

O bruto foi consolidado com SHA-256 de cada arquivo no manifesto e passou por validação de ausentes, duplicatas, tipos e valores. A ficha da rede classificou a rede-c como **(b), o padrão encaminha a um público**, sem interceptação da porta 53. O roteador recebe os dois públicos por DHCP e alterna o upstream entre eles.

A verificação de conformidade (I6) comparou o dado com o desenho experimental em 14 itens e apontou **10 divergências**. Entre elas: uma única rede; 15 domínios escolhidos à mão; só C3; picos de 10 consultas por segundo a cada público; consultas de um mesmo bloco até 1,8 s distantes; E-2 num único nome; versão HTTP e handshakes do DoH não registrados; e a sensibilidade S3, que só detecta troca de **sítio** do 1.1.1.1, enquanto a **instância** mudou em 56 de 59 passagens de rodada. Ficaram conformes: blocos completos (300 no E-1 e 120 no E-2), ordem sorteada sem viés de posição e ausência de dados que identifiquem a rede. As regras de exclusão e censura não chegaram a ser exercitadas, porque não houve falhas.

### 4.2 Visualização Gráfica

Os gráficos foram gerados por `Lab5/Sprint02/graficos.py` a partir de `inferencia.json`, que a CI regenera a cada push. Cada um vem precedido da pergunta que responde.

**Q1 — Qual resolvedor responde mais rápido em Do53?**

![](../Sprint02/resultados/graficos/g1_ecdf.svg)

*Figura 2 — G1: distribuição acumulada (ECDF) da latência Do53 no E-1, 300 consultas por resolvedor, cache natural (C3).*

*Tabela 8 — Latência Do53 por resolvedor no E-1*

| Resolvedor | Mediana (ms) | p95 (ms) | IQR ÷ mediana | RTT mediano (ms) |
| --- | --- | --- | --- | --- |
| 1.1.1.1 | 14,3 | 144,8 | 0,31 | 30,0 |
| 8.8.8.8 | 16,5 | 133,8 | 0,34 | 32,0 |
| Padrão (roteador) | 3,4 | 25,1 | 1,20 | 16,1 |

A curva do 1.1.1.1 fica à esquerda da do 8.8.8.8 em quase toda a distribuição, com uma diferença pequena e constante, e as duas **se cruzam na cauda**: o p95 do 8.8.8.8 é menor (133,8 × 144,8 ms). O padrão responde metade das consultas em até 3,4 ms — tempo compatível com respostas servidas pelo cache do próprio roteador, na rede local. As consultas acima de 100 ms (7% no 1.1.1.1 e 9% no 8.8.8.8) ficam em geral entre 100 e 300 ms, o que é compatível com resoluções que exigiram recursão. A variabilidade relativa (IQR ÷ mediana) dos dois públicos é praticamente a mesma.

**Q1 — A diferença entre 1.1.1.1 e 8.8.8.8 vale para todos os domínios?**

![](../Sprint02/resultados/graficos/g2_h-a_por_nome.svg)

*Figura 3 — G2: mediana de Δ = 1.1.1.1 − 8.8.8.8 por domínio, com o intervalo interquartil das 20 rodadas; abaixo, o agregado com IC 95%.*

O 1.1.1.1 é mais rápido em **12 de 15** domínios. Perde em `postgresql.org` (+0,8 ms), `sqlite.org` (+1,0 ms) e `gnu.org` (+59,7 ms, IQR de −29 a +139 ms) — os mesmos domínios de cauda longa que já tinham invertido no piloto. Em `gnu.org` (TTL de 300 s), uma possível explicação é o estado de cache: venceria quem respondeu do cache naquela rodada, e a instância do 1.1.1.1 que respondeu pode nem sempre ter tido a resposta em cache. A coleta não registra o estado de cache por instância, e essa explicação não foi testada.

**Q1 — A conclusão resiste às análises de sensibilidade?**

![](../Sprint02/resultados/graficos/g5_sensibilidade.svg)

*Figura 4 — G5: Δ (1.1.1.1 − 8.8.8.8) com IC 95% no cenário principal e em cada análise de sensibilidade pré-registrada.*

*Tabela 9 — Análises de sensibilidade da H-a (Δ = 1.1.1.1 − 8.8.8.8)*

| Cenário | Δ (ms) | IC 95% | p (Holm) | H-a |
| --- | --- | --- | --- | --- |
| P — principal | −2,0 | [−3,1; −1,2] | 0,022 | sustentada |
| S1 — sem consultas autoaquecidas (restam 168 de 900) | −1,1 | [−5,4; +1,3] | 0,46 | **não sustentada** |
| S2 — descontando o RTT (M11) | −0,7 | [−2,0; +2,2] | 0,93 | **não sustentada** |
| S3 — sem rodadas com troca de **sítio** do 1.1.1.1 | igual a P | — | — | sustentada (0 trocas de sítio; nada excluído) |
| S4 — timeouts como 2.000 ms | igual a P | — | — | sustentada (0 falhas) |
| S5 — sem o estrato enviesado | — | — | — | não se aplica |
| S6 — sem latências discrepantes | −1,7 | [−2,7; −1,2] | 0,007 | sustentada |

A vantagem se mantém sem os discrepantes (S6), mas **deixa de ser distinguível de zero** sem as consultas que encontraram o cache aquecido pelo próprio grupo (S1) e com o RTT descontado (S2). O RTT até o 1.1.1.1 ficou 2 ms abaixo do RTT até o 8.8.8.8 (30,0 × 32,0 ms) — o mesmo tamanho do Δ observado, o que é compatível com uma explicação por distância de rede, sem comprová-la (ver a seção 4.3).

Duas ressalvas sobre os cenários. **S3:** o 1.1.1.1 respondeu sempre do mesmo **sítio** (`gru`, São Paulo), então a S3 não excluiu nada; a **instância** dentro do sítio (12 instâncias, de `gru02` a `gru23`) mudou em 56 de 59 passagens de rodada, e esse efeito fica fora do que a S3 testa (ver as ameaças à validade interna). Entre as 8 instâncias com pelo menos 20 consultas no E-1, a mediana da latência Do53 do 1.1.1.1 foi de 13,6 a 15,8 ms: uma amplitude de 2,2 ms (maior menos menor mediana por instância), da mesma ordem do Δ. É uma medida descritiva, sem teste. Como cada rodada consulta um subconjunto diferente de domínios, a instância também se confunde com o subconjunto consultado, e a coleta não permite atribuir essa variação à instância. **S1:** como não houve zona própria, a consulta “autoaquecida” foi identificada pelo TTL da consulta anterior do grupo, e não pelo TTL autoritativo; o critério é uma aproximação.

**Q3 — Quanto DoT e DoH acrescentam ao Do53, com conexão nova e reaproveitada?**

![](../Sprint02/resultados/graficos/g3_custo_protocolo.svg)

*Figura 5 — G3: Δ = protocolo cifrado − Do53 (ms), por resolvedor e estado da conexão, com IC 95% exploratório (rodada como unidade).*

*Tabela 10 — Custo do DNS cifrado sobre o Do53, em ms, com IC 95% exploratório*

| Resolvedor | DoT nova | DoH nova | DoT reaproveitada | DoH reaproveitada |
| --- | --- | --- | --- | --- |
| 1.1.1.1 | **+57,0** [+54,2; +62,1] | **+48,1** [+45,2; +52,2] | −1,3 [−1,8; +0,5] | +0,9 [−0,5; +1,5] |
| 8.8.8.8 | **+114,3** [+110,9; +119,7] | **+107,1** [+101,6; +112,4] | −0,8 [−1,5; +0,3] | +2,1 [−0,4; +4,2] |

Com **conexão nova**, o protocolo cifrado perdeu do Do53 em 239 de 240 pares. A diferença entre os dois resolvedores **não parece se dever principalmente à distância de rede**. No DoT, o handshake TCP tem mediana praticamente igual nos dois (29 × 31 ms, cerca de 1 RTT). Já o tempo registrado para o handshake TLS 1.3 é de **17 ms no 1.1.1.1 e 69 ms no 8.8.8.8** (60 medidas de cada). Os dados indicam, portanto, uma associação entre a diferença de custo no DoT e a etapa de TLS, mas não isolam a causa. O tempo de TLS medido no cliente mistura ida e volta de rede com processamento do servidor e do cliente, e fatores como o tamanho da cadeia de certificados e a retomada de sessão não foram medidos. A medida vem, ainda, de um único nome, uma rede e um cliente. No DoH, o coletor usado neste lote não registrou os tempos de handshake (120 de 120 vazios): essa decomposição não existe, e a diferença entre os resolvedores é conhecida só no total. Com **conexão reaproveitada**, os quatro casos ficam dentro da margem de ±5 ms, e não houve nenhuma reconexão em 240 medidas (M12).

**Q4 — A latência é estável ao longo da coleta e há falhas?**

![](../Sprint02/resultados/graficos/g4_serie_rodadas.svg)

*Figura 6 — G4: mediana da latência Do53 por rodada, nas 60 rodadas do E-1, para cada resolvedor.*

Os dois públicos ficam entre cerca de 12 e 20 ms nas 60 rodadas, sem degrau — coerente com o 1.1.1.1 ter respondido sempre do mesmo sítio (`gru`), embora a instância tenha mudado quase toda rodada. O padrão tem picos isolados, compatíveis com rodadas em que o roteador não tinha a resposta em cache e precisou encaminhar a consulta. **Falhas: 0** em 600 consultas a cada público (IC de Wilson [0%; 0,64%]) e 0 em 300 ao padrão ([0%; 1,26%]). A série por rodada substitui o boxplot por faixa horária previsto (M10), porque 10 minutos de coleta cabem numa só faixa.

**Q2** não tem gráfico: sem a zona DNS do grupo, as condições sem cache (C1) e com cache quente (C2) não foram coletadas.

### 4.3 Discussão

#### Testes de hipótese e tamanho do efeito

O **Friedman** rejeita a igualdade dos três resolvedores (Q = 20,9; gl = 2; p = 2,8 × 10⁻⁵), e os 15 domínios concordam bastante na ordem — padrão, depois 1.1.1.1, depois 8.8.8.8 (W de Kendall = 0,70). Os contrastes pareados, com correção de Holm:

*Tabela 11 — Contrastes pareados do E-1 (Wilcoxon bilateral, correção de Holm)*

| Comparação | Δ mediano | IC 95% | p (Holm) | r | δ de Cliff | Vitórias do 1.1.1.1 |
| --- | --- | --- | --- | --- | --- | --- |
| 1.1.1.1 − 8.8.8.8 | **−2,0 ms** (−12%) | [−3,1; −1,2] | 0,022 | 0,59 | +0,64 | 71% [61%; 80%] |
| 1.1.1.1 − padrão | **+10,4 ms** (+310%) | [+9,3; +11,4] | 0,0002 | 0,87 | −0,88 | 14% [7%; 23%] |

Em linguagem simples: o 1.1.1.1 ganha do 8.8.8.8 com muita regularidade (71% dos blocos decididos), mas por apenas 2 ms. Os tamanhos de efeito “grandes” (r = 0,59 e δ de Cliff = +0,64) medem **consistência** — com que frequência um resolvedor ganha do outro —, e não o tamanho da diferença, que está no Δ. Para quem usa, 2 ms numa resolução DNS ficam muito abaixo do limite de percepção de cerca de 100 ms [23]. O Wilcoxon é feito sobre a mediana de Δ por domínio (−1,8 ms); o −2,0 ms da tabela é a mediana dos 300 pares, com IC por bootstrap por conglomerado.

#### Hipóteses informais × resultados

*Tabela 12 — Hipóteses informais × resultados*

| Hipótese | Resultado | Por quê |
| --- | --- | --- |
| **H-a** | **Parcialmente confirmada** | Sustentada pelo critério pré-registrado (p Holm = 0,022, com o sinal previsto), mas some sem as consultas que o próprio estudo aqueceu (S1) e com o RTT descontado (S2). A diferença tem o tamanho da diferença de RTT (30 × 32 ms) e da amplitude das medianas entre instâncias anycast (2,2 ms; seção 4.2); não pode ser atribuída ao software do resolvedor. |
| **H-b** | **Não testada** | Sem C1 e C2. Em C3, o padrão foi o mais rápido (3,4 ms de mediana), o que é compatível com a primeira metade da hipótese; os picos da Figura 6 sugerem a segunda metade, sem teste. |
| **H-c** | **Confirmada como indício** | Conexão nova: +48 a +114 ms, perdendo do Do53 em 239 de 240 pares. Conexão reaproveitada: −1,3 a +2,1 ms, dentro da margem de ±5 ms. É exploratória, porque a unidade pré-registrada (janela de 6 h) tem um único valor nesta coleta. |

A S2 levanta uma explicação alternativa, mas não a confirma: o RTT é uma única medida TCP por rodada, e a diferença de RTT entre os dois públicos oscila de −12 a +8 ms no IQR. Subtrair uma covariável tão ruidosa soma o ruído dela ao Δ — o IC ajustado é quase o dobro do original e ainda contém o −2,0 ms. A leitura compatível com os dados é que **esta coleta não separa** distância de tempo de servidor. Já a S1 indica que, com uma rodada a cada 10 s, 81% das consultas do E-1 (732 de 900) encontraram a resposta ainda no cache aquecido pela consulta anterior do grupo, segundo o critério aproximado pelo TTL descrito na seção 4.2.

#### Impacto para usuários e empresas

As estimativas abaixo são **extrapolações ilustrativas, não resultados observados**: aplicam os Δ medidos nesta única rede, em cerca de 10 minutos, a premissas que não foram testadas no experimento — 1 a 2 resoluções DNS no caminho crítico de uma página e cerca de 100 ms como limite de percepção [23]. Servem para dimensionar ordens de grandeza, e não como ganhos esperados para outros usuários ou redes.

- Trocar o 8.8.8.8 pelo 1.1.1.1 em Do53 economizaria **2 a 4 ms por página** (Δ de 2 ms × 1 a 2 resoluções), bem abaixo do limite de percepção. O grupo optou por não apresentar um agregado nacional em horas por dia, porque ele dependeria mais das premissas que dos dados. O cálculo exigiria multiplicar o Δ por cerca de 38 milhões de usuários: 157 milhões de internautas [22] × 24,1%, parcela estimada por amostragem pelo APNIC Labs para os usuários brasileiros atendidos pelo Google Public DNS [1]. Exigiria também um número de resoluções por usuário por dia conhecido apenas em ordem de grandeza (cerca de 10³, derivado de uma medição de 2011 em rede universitária [19] e do número de terceiros por página [16]). Além disso, o Δ vem de uma única rede, deixa de ser distinguível de zero na S1 e na S2 e não pode ser atribuído ao resolvedor. O impacto defensável é qualitativo: nesta rede, trocar de resolvedor público em Do53 não traz ganho perceptível ao usuário.
- Com o DNS cifrado no navegador, que reaproveita a conexão [30], o custo adicional é **praticamente zero** depois da primeira consulta.
- Para clientes que reconectam com frequência (aplicativos móveis, dispositivos IoT), a escolha do resolvedor pesaria **mais de 25 vezes** o que pesa em Do53, se a diferença medida nesta rede se repetir nesses clientes: cerca de 57 ms (DoT) a 59 ms (DoH) por conexão nova a favor do 1.1.1.1, contra 2 ms em Do53.
- Nesta rede, o roteador com cache local respondeu, em mediana, cerca de 10 ms mais rápido que o 1.1.1.1 (Δ de +10,4 ms) — mais do que a diferença entre os dois resolvedores públicos.
- Zero falhas em 10 minutos não distinguem os serviços; contra indisponibilidades como a de julho de 2025 [7], a proteção é configurar um secundário de outro operador.

#### Ameaças à validade

Classificadas conforme Wohlin et al. [34]:

- **Validade de conclusão.** A unidade de inferência do teste primário é o domínio, e havia 15: o Wilcoxon exato tem pouco poder, e a H-a passou com p = 0,022, perto do limite. O efeito é heterogêneo (o 1.1.1.1 perde em 3 de 15 domínios). O E-2 usa a rodada como unidade, e rodadas a 10 s não são independentes, por isso seus IC são otimistas e ficam fora dos vereditos. Mitigação: hipóteses, regras de decisão e sensibilidades registradas antes da análise, e todos os números gerados por scripts versionados.
- **Validade interna.** Blocos completos e ordem sorteada protegem a comparação contra efeitos de ordem e eventos externos. Três fatores, porém, se confundem com o efeito do resolvedor: o aquecimento do cache pelas próprias rodadas (81% das consultas do E-1); a diferença de distância de rede; e a troca de instância anycast do 1.1.1.1 (12 instâncias, troca em 56 de 59 passagens de rodada). Por isso a diferença não é atribuída ao software do resolvedor.
- **Validade interna — carga acima do previsto.** O limite combinado era de 1 consulta por segundo por serviço, mas a coleta teve picos de 10 consultas por segundo a cada resolvedor público (seção 4.1). A divergência pode afetar a validade interna por três caminhos: (i) **cache** — a cadência alta aumenta a chance de uma consulta encontrar a resposta aquecida pela anterior do próprio grupo, justamente o fator cuja remoção (S1) desfaz a vantagem do 1.1.1.1; (ii) **latência** — rajadas podem acionar limitação de taxa, filas ou priorização no resolvedor, no roteador ou no Wi-Fi; (iii) **comportamento do resolvedor** — a distribuição das consultas entre instâncias anycast pode responder ao volume recebido. Os dados não permitem demonstrar nem descartar esses efeitos: não houve falhas, SERVFAIL ou REFUSED (nenhum sinal visível de limitação de taxa) e as medianas por rodada ficaram estáveis (Figura 6), mas não há uma condição com a cadência prevista para comparação. O efeito da carga fica registrado como ameaça não quantificada.
- **Validade de construto.** Mede-se latência e falha no cliente, e não “qualidade”: privacidade, filtragem e concentração de mercado ficaram de fora. O “padrão” é um roteador doméstico que encaminha, e não o resolvedor de um provedor. Sem zona própria, o estado de cache não foi controlado. A latência no cliente inclui o processamento do Python, e o custo do DNS cifrado foi medido em um domínio e um cliente.
- **Validade externa.** Uma rede doméstica em Wi-Fi, 10 minutos de uma tarde, IPv4, registros A, instâncias de São Paulo. A vantagem de um resolvedor depende da rota entre o provedor e os pontos de presença, e pode inverter em outra rede.

#### O que as inovações acrescentaram

As covariáveis (I2) e as análises de sensibilidade (I4) mudaram a leitura da H-a: sem elas, o relatório diria “o 1.1.1.1 é 12% mais rápido”; com elas, diz que a diferença tem o tamanho da diferença de RTT e da amplitude entre instâncias anycast e não pode ser atribuída ao resolvedor. A separação entre conexão nova e reaproveitada (I1) produziu o achado mais robusto do estudo, e a decomposição dos handshakes (I2), disponível só para o DoT, associou a diferença entre os resolvedores à etapa de TLS, e não ao handshake TCP — uma associação descritiva, que não isola a causa; no DoH há apenas o custo total. A validação da rede (I3) mostrou que o “padrão” era um encaminhador, o que mudou o sentido da comparação com ele. A conformidade (I6) e a cadeia verificada (I5) deixaram explícito e auditável o que o dado cobre e o que não cobre.

## 5. Conclusão

Na rede estudada, o 1.1.1.1 respondeu em Do53 um pouco mais rápido que o 8.8.8.8, de forma consistente, mas por uma margem (2 ms) que não se percebe, que não resiste a todas as análises de sensibilidade (deixa de ser distinguível de zero na S1 e na S2) e que não pode ser atribuída ao resolvedor. A variabilidade relativa dos dois é praticamente a mesma, e na cauda o 8.8.8.8 se saiu melhor. O resolvedor padrão — um roteador que guarda cache — foi o mais rápido dos três, o que mostra o valor de um cache local, e não a qualidade de um resolvedor.

O achado mais firme está no DNS cifrado, ainda que exploratório (um nome, uma rede, rodada como unidade): **abrir** a conexão custou de 48 a 114 ms, e **reaproveitá-la** custou praticamente nada. É também onde a escolha do resolvedor pesou de verdade nesta rede: com conexão nova, o 8.8.8.8 custou cerca do dobro do 1.1.1.1, no DoT e no DoH. No DoT, os dados associam essa diferença ao handshake TLS (17 ms contra 69 ms, com handshake TCP semelhante), o que sugere, sem comprovar, um custo maior no estabelecimento do TLS; no DoH os handshakes não foram registrados, e só o total é conhecido (+48,1 contra +107,1 ms). A Q2 ficou sem resposta, por falta da zona DNS própria, e a Q4 só pôde ser descrita: nenhuma falha em 1.500 consultas.

**Limitações.** Uma rede, cerca de 10 minutos, 15 domínios, só cache natural, um cliente e picos de carga acima do limite combinado. A pesquisa é aplicada; explicativa na Q1 e descritiva e exploratória na Q3 e na Q4; quantitativa; experimental, apoiada por pesquisa documental; transversal com medidas repetidas; um experimento controlado de campo, em blocos completos aleatorizados, em um único local — evidência preliminar de alcance local [18]. A resposta não se estende a “redes de acesso brasileiras” em geral.

**Recomendações, como consultoria a um time real:**

1. **Usuário doméstico:** não trocar de resolvedor público esperando navegar mais rápido; ligar o DNS cifrado no navegador, que reaproveita a conexão e quase não acrescenta latência.
2. **Administrador de rede pequena:** manter o roteador ou um encaminhador local como DNS dos aparelhos, apontando para o público escolhido, e configurar um secundário de outro operador contra indisponibilidades.

3. **Quem desenvolve clientes com DoT ou DoH:** reaproveitar a conexão sempre que possível e medir o custo de abrir a conexão com cada provedor na rede dos usuários antes de escolher — é ali que está a diferença entre eles (no DoT, os dados desta rede a associam ao handshake TLS).

**O que faríamos diferente.** Coletar em várias redes (inclusive cabeadas e com o resolvedor do provedor como padrão), em diferentes dias e horários, com uma amostra maior de domínios sorteada da Tranco [20][31] e uma zona DNS própria para responder à Q2. O instrumento já está pronto para isso, com a cadência ética e a ordem por bloco corrigidas. Das inovações, valem expansão a I1 (custo por estado da conexão, em mais clientes e sistemas operacionais) e a I2 (RTT e instância anycast medidos **por consulta**, e não por rodada, para separar a rota do tempo de servidor).

**Disponibilidade dos dados.** Dados brutos, bases, scripts, resultados e testes estão no repositório, na pasta `Lab5`. A CI regenera cada resultado a cada push e o compara com a versão publicada.

## 6. Referências

[1] APNIC LABS. *Use of DNS Resolvers for Brazil (BR)*. Série diária, valor de 16 nov. 2026. Disponível em: https://stats.labs.apnic.net/rvrs/BR. Acesso em: 18 nov. 2026.

[2] BASILI, Victor R.; CALDIERA, Gianluigi; ROMBACH, H. Dieter. The Goal Question Metric Approach. In: MARCINIAK, John J. (ed.). *Encyclopedia of Software Engineering*. New York: John Wiley & Sons, 1994. v. 1, p. 528–532.

[3] BELSON, David; GERHART, Hannes. *Some TXT about, and A PTR to, new DNS insights on Cloudflare Radar*. Cloudflare Blog, 27 fev. 2025. Disponível em: https://blog.cloudflare.com/new-dns-section-on-cloudflare-radar/. Acesso em: 18 nov. 2026.

[4] BÖTTGER, Timm et al. An Empirical Study of the Cost of DNS-over-HTTPS. In: *Proceedings of the Internet Measurement Conference (IMC ’19)*. Amsterdam: ACM, 2019.

[5] CLIFF, Norman. Dominance statistics: Ordinal analyses to answer ordinal questions. *Psychological Bulletin*, v. 114, n. 3, p. 494–509, 1993.

[6] CLOUDFLARE. *1.1.1.1 — Cloudflare 1.1.1.1 docs*. Disponível em: https://developers.cloudflare.com/1.1.1.1/. Acesso em: 18 nov. 2026.

[7] CLOUDFLARE. *Cloudflare 1.1.1.1 incident on July 14, 2025*. Cloudflare Blog, 15 jul. 2025. Disponível em: https://blog.cloudflare.com/cloudflare-1-1-1-1-incident-on-july-14-2025. Acesso em: 18 nov. 2026.

[8] CLOUDFLARE. *Encryption — 1.1.1.1 docs*. Disponível em: https://developers.cloudflare.com/1.1.1.1/encryption/. Acesso em: 18 nov. 2026.

[9] DAVISON, A. C.; HINKLEY, D. V. *Bootstrap Methods and their Application*. Cambridge: Cambridge University Press, 1997.

[10] DNSPYTHON CONTRIBUTORS. *dnspython — DNS Query Support*. Disponível em: https://dnspython.readthedocs.io/en/stable/query.html. Acesso em: 18 nov. 2026.

[11] EFRON, Bradley; TIBSHIRANI, Robert J. *An Introduction to the Bootstrap*. New York: Chapman & Hall, 1993.

[12] FRIEDMAN, Milton. The use of ranks to avoid the assumption of normality implicit in the analysis of variance. *Journal of the American Statistical Association*, v. 32, n. 200, p. 675–701, 1937.

[13] HOFFMAN, P.; McMANUS, P. *RFC 8484: DNS Queries over HTTPS (DoH)*. IETF, out. 2018.

[14] HOLM, Sture. A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, v. 6, n. 2, p. 65–70, 1979.

[15] HOUNSEL, Austin et al. Comparing the Effects of DNS, DoT, and DoH on Web Performance. In: *Proceedings of The Web Conference 2020 (WWW ’20)*. Taipei: ACM, 2020.

[16] HTTP ARCHIVE. *Web Almanac 2024 — Third Parties*. Disponível em: https://almanac.httparchive.org/en/2024/third-parties. Acesso em: 28 nov. 2026.

[17] HU, Z. et al. *RFC 7858: Specification for DNS over Transport Layer Security (TLS)*. IETF, maio 2016.

[18] KITCHENHAM, Barbara. *Procedures for Performing Systematic Reviews*. Keele University Technical Report TR/SE-0401, 2004.

[19] KRISHNAN, Srinivas; MONROSE, Fabian. An Empirical Study of the Performance, Security and Privacy Implications of Domain Name Prefetching. In: *Proceedings of the IEEE/IFIP International Conference on Dependable Systems and Networks (DSN 2011)*. Hong Kong: IEEE, 2011. Disponível em: https://www.cs.unc.edu/~fabian/papers/dsn11.pdf.

[20] LE POCHAT, Victor et al. Tranco: A Research-Oriented Top Sites Ranking Hardened Against Manipulation. In: *Proceedings of the 2019 Network and Distributed System Security Symposium (NDSS)*. San Diego, 2019.

[21] LU, Chaoyi et al. An End-to-End, Large-Scale Measurement of DNS-over-Encryption: How Far Have We Come? In: *Proceedings of the Internet Measurement Conference (IMC ’19)*. Amsterdam: ACM, 2019. p. 22–35.

[22] NIC.br; CETIC.BR. *TIC Domicílios 2025 — resumo executivo*. São Paulo: Comitê Gestor da Internet no Brasil, 2026. Disponível em: https://www.cetic.br/media/docs/publicacoes/2/pt-br/20260511173151/tic_domicilios_2025_resumoexecutivo%20pt.pdf. Acesso em: 28 nov. 2026.

[23] NIELSEN, Jakob. *Usability Engineering*. San Francisco: Morgan Kaufmann, 1993.

[24] PERFOPS. *DNSPerf — DNS Resolvers*. Disponível em: https://www.dnsperf.com/#!dns-resolvers. Acesso em: 18 nov. 2026.

[25] PRINCE, Matthew. *Announcing 1.1.1.1: the fastest, privacy-first consumer DNS service*. Cloudflare Blog, 1 abr. 2018. Disponível em: https://blog.cloudflare.com/announcing-1111/. Acesso em: 18 nov. 2026.

[26] PRODANOV, Cleber Cristiano; FREITAS, Ernani Cesar de. *Metodologia do trabalho científico: métodos e técnicas da pesquisa e do trabalho acadêmico*. 2. ed. Novo Hamburgo: Feevale, 2013.

[27] RESCORLA, E. *RFC 8446: The Transport Layer Security (TLS) Protocol Version 1.3*. IETF, ago. 2018.

[28] ROMANO, Jeanine et al. Appropriate statistics for ordinal level data: Should we really be using t-test and Cohen’s d for evaluating group differences on the NSSE and other surveys? In: *Annual Meeting of the Florida Association of Institutional Research*, 2006.

[29] TEAM CYMRU. *IP to ASN Mapping Service*. Disponível em: https://www.team-cymru.com/ip-asn-mapping. Acesso em: 18 nov. 2026.

[30] THE CHROMIUM PROJECTS. *DNS over HTTPS (aka DoH)*. Disponível em: https://www.chromium.org/developers/dns-over-https. Acesso em: 28 nov. 2026.

[31] TRANCO. *Methodology*. Disponível em: https://tranco-list.eu/methodology. Acesso em: 18 nov. 2026.

[32] WILCOXON, Frank. Individual comparisons by ranking methods. *Biometrics Bulletin*, v. 1, n. 6, p. 80–83, 1945.

[33] WILSON, Edwin B. Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association*, v. 22, n. 158, p. 209–212, 1927.

[34] WOHLIN, Claes et al. *Experimentation in Software Engineering*. Berlin: Springer, 2012.

[35] ZUSE, Horst. *A framework of software measurement*. Berlin: Walter de Gruyter, 2013.
