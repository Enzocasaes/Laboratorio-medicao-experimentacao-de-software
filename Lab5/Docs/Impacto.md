# Lab05 — Impacto dos resultados para usuários e empresas

**Issue 07 · Participante C · 28/11/2026**

Este documento traduz os resultados da S02 em impacto no uso real dos serviços
DNS. As estimativas são **ordens de grandeza**, construídas sobre premissas
explícitas (seção 3). Elas não ampliam o alcance do experimento: os números
medidos valem para uma rede, durante 10 minutos (ver
[`AmeacasAValidade.md`](AmeacasAValidade.md), seções 7 e 8).

---

## 1. Resultados que servem de entrada

Todos vêm de [`testes_hipotese.md`](../Sprint02/resultados/testes_hipotese.md)
e [`descritiva.md`](../Sprint02/resultados/descritiva.md) (base validada, lote
`provisoria`).

| # | Diferença entre tratamentos | Valor | Força | Relevante na prática? |
| --- | --- | --- | --- | --- |
| **E1** | 1.1.1.1 − 8.8.8.8, Do53 | **−2,0 ms** na mediana (IC [−3,1; −1,2]) | sustentada no teste primário; **some** sem as consultas autoaquecidas (S1) e com o RTT descontado (S2) | pouco: ver 4.1 |
| **E2** | padrão (roteador) − 1.1.1.1, Do53 | **−10,4 ms** (IC [−11,4; −9,3]) | forte nesta rede | sim, para quem administra a rede: ver 4.2 |
| **E3** | DoT/DoH com conexão **nova** − Do53 | +48 a +57 ms (1.1.1.1); +107 a +114 ms (8.8.8.8) | exploratório, mas com efeito muito acima do ruído | **sim**: ver 4.3 |
| **E4** | DoT/DoH com conexão **reaproveitada** − Do53 | entre −1,3 e +2,1 ms | exploratório | sim: é o que torna o DNS cifrado barato |
| **E5** | handshake TLS do DoT | 17 ms (1.1.1.1) × 69 ms (8.8.8.8) | descritivo, 60 medidas de cada | sim, para clientes que reconectam com frequência |
| **E6** | falhas | 0 em 1.500 consultas (IC de Wilson até 0,64% por público) | descritivo | não distingue os resolvedores |

## 2. Números públicos sobre o uso dos serviços

| Dado | Valor | Fonte |
| --- | --- | --- |
| Usuários de internet no Brasil, 2025 | **157 milhões** (163 milhões no conceito ampliado) | TIC Domicílios 2025, CGI.br/Cetic.br [R44] |
| Usuários brasileiros amostrados atendidos pelo 1.1.1.1 | **7,539%** (16/11/2026) | APNIC Labs [R8] |
| Usuários brasileiros amostrados atendidos pelo Google Public DNS | **24,093%** (16/11/2026) | APNIC Labs [R8] |
| Mesmos indicadores no mundo | 4,279% (1.1.1.1) e 12,067% (Google) | APNIC Labs [R9] |
| Volume do 1.1.1.1 | média de 1,9 trilhão de consultas por dia (declarado pelo operador) | Cloudflare [R7] |
| Volume do Google Public DNS | "well over a trillion queries per day" (declarado em 2018; não há número oficial mais recente) | Google [R45] |
| Terceiros por página | mediana de 27 provedores terceiros por site no top 1 milhão (66 no top mil), cada um com pelo menos um nome a resolver | HTTP Archive, Web Almanac 2024 [R47] |
| DNS cifrado nos navegadores | o Chrome, no modo automático, passa a usar o DoH **do mesmo provedor** já configurado quando ele está na lista de provedores compatíveis | Chromium [R46] |
| Indisponibilidade de 14/07/2025 | 62 minutos, atingindo "the majority of 1.1.1.1 users globally" | Cloudflare [R6] |

**Como ler o APNIC.** O percentual é a proporção de usuários amostrados, por
anúncios on-line, cujas consultas chegam ao resolvedor, ponderada pela
população de internautas do país [R11][R19]. Não é fatia de consultas, e um
usuário pode aparecer em mais de um resolvedor. Multiplicar esse percentual
pelo número de internautas dá uma **ordem de grandeza** de quantas pessoas
usam cada serviço, não uma contagem.

| Estimativa derivada | Conta | Ordem de grandeza |
| --- | --- | --- |
| Brasileiros com consultas atendidas pelo 1.1.1.1 | 157 mi × 7,5% | **≈ 12 milhões** |
| Brasileiros com consultas atendidas pelo Google Public DNS | 157 mi × 24,1% | **≈ 38 milhões** |

## 3. Premissas das estimativas

| # | Premissa | Por que é razoável | Se estiver errada |
| --- | --- | --- | --- |
| **P1** | As diferenças medidas na `rede-c` valem, em ordem de grandeza, para uma rede doméstica típica atendida pelos mesmos PoPs de São Paulo | é o único dado do estudo | em outra rede, o sinal de E1 pode inverter (VE6); E3 e E5 dependem menos da rede, porque são dominados pelo handshake |
| **P2** | Um usuário gera da ordem de **10³ resoluções por dia que chegam ao resolvedor**, depois dos caches do navegador e do sistema | dezenas de nomes por página [R47]; numa rede universitária, a razão consultas/cliente/dia, derivada dos números de Krishnan e Monrose, fica em ≈ 1.600 [R49] | o total diário escala linearmente: 10× mais resoluções, 10× mais tempo agregado; o impacto por página não muda |
| **P3** | Só **1 a 2 resoluções** por carregamento de página ficam no caminho crítico. As demais correm em paralelo com o download | o navegador resolve o nome principal antes de tudo e os de terceiros em paralelo | se houver cadeias de redirecionamento, o número cresce, mas continua pequeno |
| **P4** | Abaixo de **100 ms**, uma espera é percebida como instantânea | limite clássico de tempo de resposta de Nielsen [R48] | o limite é aproximado; o argumento é de ordem de grandeza |
| **P5** | Com DNS cifrado, o navegador **mantém a conexão aberta** e paga o handshake raramente | comportamento descrito pelo Chromium [R46]; 0 reconexões em 240 medidas com conexão reaproveitada (M12) | um cliente que abra uma conexão por consulta paga E3 em toda consulta |
| **P6** | O número de usuários de cada serviço é o da seção 2 | APNIC + TIC Domicílios | erro proporcional no agregado; nenhum efeito por usuário |

## 4. Estimativas de impacto

### 4.1 Trocar o 8.8.8.8 pelo 1.1.1.1 em Do53 (E1)

| Escala | Conta | Estimativa | Leitura |
| --- | --- | --- | --- |
| Por resolução | Δ medido | **2 ms** (faixa do IC: 1,2 a 3,1 ms; **0 ms** se a vantagem for de rota, S2) | — |
| Por página | 1 a 2 resoluções no caminho crítico (P3) × 2 ms | **2 a 4 ms** | 2% a 4% do limite de percepção (P4): **imperceptível** |
| Por usuário e por dia | 10³ resoluções (P2) × 2 ms | **≈ 2 s por dia**, quase todos em paralelo com outras esperas | não vira tempo de espera percebido |
| Agregado, Brasil | ≈ 38 milhões de usuários do Google (seção 2) × 2 s | ≈ 7,6 × 10⁷ s ≈ **21 mil horas por dia** | número grande, mas é a **soma de fragmentos de milissegundos** que ninguém percebe; não é tempo devolvido a alguém |

**Conclusão para o usuário:** nesta rede, a escolha entre 1.1.1.1 e 8.8.8.8
em Do53 **não tem impacto perceptível**. A recomendação "troque para o 1.1.1.1
para navegar mais rápido" não é sustentada pelos dados. O agregado de 21 mil
horas por dia ilustra por que somar ganhos imperceptíveis engana: dividido por
pessoa e por página, ele volta a ser 2 a 4 ms.

### 4.2 Manter um cache local no roteador (E2)

O roteador da `rede-c` respondeu 10,4 ms mais rápido que o 1.1.1.1 porque
responde do próprio cache, a um salto de distância. A estimativa só vale para
redes como esta, classe (b), em que o roteador guarda cache e encaminha a um
público.

| Escala | Conta | Estimativa |
| --- | --- | --- |
| Por resolução respondida do cache | Δ medido | ≈ 10 ms |
| Por página | 1 a 2 resoluções críticas × 10 ms | 10 a 20 ms: ainda abaixo do limite de percepção, mas 5× o efeito de E1 |

**Para quem administra uma rede doméstica ou de uma pequena empresa:**
configurar o resolvedor público **direto em cada aparelho** troca uma resposta
local de ≈ 3 ms por uma ida à internet de ≈ 14 ms. Manter o roteador (ou um
encaminhador local) como DNS dos aparelhos, apontando para o público
escolhido, aproveita o cache local e mantém a escolha do operador. O ganho é
pequeno, mas maior que o da troca de resolvedor.

### 4.3 DNS cifrado: abrir conexão é caro, reaproveitar é quase de graça (E3, E4, E5)

É o resultado com mais consequência prática.

| Situação | Custo extra por consulta, nesta rede | Leitura |
| --- | --- | --- |
| Conexão reaproveitada (navegador com DoH ligado, P5) | −1,3 a +2,1 ms | o usuário **não paga** pela privacidade do DNS cifrado |
| Conexão nova, 1.1.1.1 | +48 a +57 ms | metade do limite de percepção, numa única consulta |
| Conexão nova, 8.8.8.8 | +107 a +114 ms | acima do limite de percepção (P4) numa única consulta |

**Por que a escolha do resolvedor importa mais no DNS cifrado.** Em Do53, a
diferença entre os dois públicos é de 2 ms. Com conexão nova, ela passa a
57 ms no DoT e 59 ms no DoH, mais de **25 vezes maior**. Quase toda está no
handshake TLS (17 ms × 69 ms, 52 ms de diferença); o handshake TCP é
praticamente igual nos dois (29 × 31 ms). Isso afeta clientes que
reabrem a conexão com frequência: aparelhos que trocam de rede, que acordam da
suspensão ou que fecham a conexão ociosa. Para eles, nesta rede, o 1.1.1.1
economiza ≈ 50 ms a cada reconexão.

**Para empresas que desenvolvem aplicações com DoH ou DoT:** a decisão que mais
pesa não é o resolvedor, e sim **reaproveitar a conexão**. Um cliente que abre
uma conexão por consulta paga de 50 a 110 ms em toda resolução. Um que mantém a
conexão paga isso uma vez. Depois disso, vale **medir o handshake** dos
candidatos na rede real dos usuários antes de escolher: foi ali, e não na
distância, que os dois públicos diferiram.

### 4.4 Confiabilidade (E6)

O experimento não mediu falhas: 0 em 1.500 consultas não distingue os
serviços. O impacto de uma falha é conhecido por fonte documental: em
14/07/2025, o 1.1.1.1 ficou 62 minutos indisponível para a maioria dos
usuários no mundo [R6]. Pela estimativa da seção 2, isso representaria da
ordem de **12 milhões de usuários no Brasil** sem resolução de nomes, a menos
que tivessem um resolvedor secundário de **outro** operador.

**Para empresas e administradores:** configurar como secundário um resolvedor
de operador diferente (por exemplo, 1.1.1.1 e 8.8.8.8, ou o do provedor) custa
nada e protege contra esse tipo de evento. É uma recomendação de boa prática
apoiada em fonte documental, não num resultado deste experimento.

## 5. Síntese

| Para quem | Impacto estimado | Confiança |
| --- | --- | --- |
| Usuário doméstico em Do53 | trocar 8.8.8.8 por 1.1.1.1: **2 a 4 ms por página**, imperceptível | baixa (uma rede, efeito frágil) |
| Usuário com DNS cifrado no navegador | custo **≈ 0** depois da primeira consulta | média (exploratório, mas efeito grande e consistente) |
| Cliente que reconecta com frequência | **≈ 50 ms por reconexão** a favor do 1.1.1.1, nesta rede | baixa a média |
| Administrador de rede pequena | cache local no roteador: ≈ 10 ms por resolução em cache | média, só para redes classe (b) |
| Empresa que desenvolve aplicação | reaproveitar a conexão evita 50 a 110 ms por consulta | média |
| Qualquer um | resolvedor secundário de outro operador contra indisponibilidade | documental, fora do experimento |

## 6. Limitações das estimativas

1. **Uma rede, 10 minutos.** Toda entrada da seção 1 vem da `rede-c`. Em
   outra rede, sobretudo em outro provedor, E1 pode inverter (VE6), e E2 não
   existe se o padrão for o resolvedor do provedor (classe (a)).
2. **E1 pode ser zero.** Descontado o RTT, a vantagem do 1.1.1.1 deixa de ser
   distinguível de zero (S2). A estimativa de 4.1 é um **limite superior**
   plausível, não um ganho esperado.
3. **E3 a E5 são exploratórios.** A unidade pré-registrada tem um único valor,
   e o E-2 usou um único nome. A diferença de handshake TLS entre os dois
   públicos pode depender do horário e da instância.
4. **P2 é uma ordem de grandeza.** Não há medição pública recente de
   resoluções por usuário por dia. O número de Krishnan e Monrose [R49] é
   antigo e vem de uma rede universitária. Por isso nenhuma conclusão depende
   do agregado diário; as conclusões usam a escala por página.
5. **Os percentuais do APNIC não são contagens** (seção 2). As estimativas de
   12 e 38 milhões de usuários servem só para dimensionar.
6. **Nada sobre privacidade, filtragem ou concentração.** Uma decisão real
   entre resolvedores pesa essas dimensões, que o experimento não mediu (VK1).

**O que este documento não afirma:** que o 1.1.1.1 seja mais rápido no
Brasil; que trocar de resolvedor melhore a navegação; que algum serviço seja
mais confiável; que o DNS cifrado deixe a internet mais lenta para quem usa
navegador.

---

**Referências** novas neste documento ([R44]–[R49]); as demais seguem a
numeração de [`PlanejamentoEPesquisa.md`](PlanejamentoEPesquisa.md), seção 12.
A lista usada no relatório está em [`RelatorioFinal.md`](RelatorioFinal.md), seção 7.

- **[R44]** NÚCLEO DE INFORMAÇÃO E COORDENAÇÃO DO PONTO BR (NIC.br); CETIC.BR.
  *Pesquisa sobre o uso das tecnologias de informação e comunicação nos
  domicílios brasileiros: TIC Domicílios 2025 — resumo executivo*. São Paulo:
  Comitê Gestor da Internet no Brasil, 2026. Disponível em:
  https://www.cetic.br/media/docs/publicacoes/2/pt-br/20260511173151/tic_domicilios_2025_resumoexecutivo%20pt.pdf.
  Acesso em: 28/11/2026.
- **[R45]** GOOGLE. *Google Public DNS turns 8.8.8.8 years old*. Google
  Security Blog, ago. 2018. Disponível em:
  https://security.googleblog.com/2018/08/google-public-dns-turns-8888-years-old.html.
  Acesso em: 28/11/2026.
- **[R46]** THE CHROMIUM PROJECTS. *DNS over HTTPS (aka DoH)*. Disponível em:
  https://www.chromium.org/developers/dns-over-https. Acesso em: 28/11/2026.
- **[R47]** HTTP ARCHIVE. *Web Almanac 2024 — Third Parties*. Disponível em:
  https://almanac.httparchive.org/en/2024/third-parties. Acesso em: 28/11/2026.
- **[R48]** NIELSEN, Jakob. *Usability Engineering*. San Francisco: Morgan
  Kaufmann, 1993. Cap. 5 (limites de tempo de resposta).
- **[R49]** KRISHNAN, Srinivas; MONROSE, Fabian. An Empirical Study of the
  Performance, Security and Privacy Implications of Domain Name Prefetching.
  In: *Proceedings of the IEEE/IFIP International Conference on Dependable
  Systems and Networks (DSN 2011)*. Hong Kong: IEEE, 2011. Disponível em:
  https://www.cs.unc.edu/~fabian/papers/dsn11.pdf.
