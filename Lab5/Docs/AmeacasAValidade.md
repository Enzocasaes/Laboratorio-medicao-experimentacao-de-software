# Lab05 — Ameaças à validade do experimento

**Issue #130 e #131 · Participante B · 26/11/2026**
**Revisão e consolidação das limitações · Participante A · 28/11/2026**

> **O que a revisão de 28/11/2026 mudou.** Os quatro tipos de ameaça foram
> relidos contra o que foi de fato executado. A base é o lote `provisoria`
> (D13), e ela é a **base final** da S02: a coleta definitiva de 7 dias foi
> iniciada em 28/11/2026 e interrompida depois de 1 rodada, descartada (D14).
> Entraram oito ameaças novas, marcadas com *(nova)*: VC6, VC7, VI8, VI9, VK7,
> VK8, VK9 e VE6. Também entraram três seções: **7. Limitações que permanecem
> após a execução**, **8. Como as limitações afetam a interpretação** e
> **9. Texto para o relatório final**. Quando uma ameaça dependeria de uma
> coleta futura para ser resolvida, a coluna "Situação" diz isso.

Este documento é o registro consolidado das ameaças à validade do experimento
**como ele foi executado**, e não como foi planejado. Ele substitui, para o
relatório final, as listas parciais que existiam espalhadas:

| Onde estava | O que era | O que vale agora |
| --- | --- | --- |
| [`PlanejamentoEPesquisa.md`](PlanejamentoEPesquisa.md), seção 10.7 | ameaças **previstas**, antes de medir (tabela original do Participante A) | incorporada aqui; continua válida como registro do que era esperado |
| [`ProtocoloExperimental.md`](ProtocoloExperimental.md), seção 7 | divergências V1–V12 entre plano e implementação | as que viraram ameaça estão aqui |
| [`../Sprint02/resultados/README.md`](../Sprint02/resultados/README.md), seção 6 | ameaças por resultado | continua, como leitura rápida ao lado dos números |

A classificação é a de Wohlin et al. [R18]: **conclusão**, **interna**,
**construto** e **externa**.

## Como a gravidade foi atribuída

Severidade não é opinião sobre o quanto a ameaça é feia; é o quanto ela pode
mudar a conclusão desta coleta.

| Grau | Significa |
| --- | --- |
| **Alta** | pode **inverter** ou anular a conclusão. O relatório não pode afirmar o resultado sem citar a ameaça na mesma frase |
| **Média** | muda a **magnitude** ou o alcance, não o sinal |
| **Baixa** | limita a leitura, sem afetar o resultado |

As evidências apontam para números gerados, nunca para memória:
[`descritiva.md`](../Sprint02/resultados/descritiva.md),
[`conformidade_metodologica.md`](../Sprint02/resultados/conformidade_metodologica.md),
[`testes_hipotese.md`](../Sprint02/resultados/testes_hipotese.md) e
[`analise_rede-c.md`](../Sprint02/resultados/analise_rede-c.md).

---

## 1. Validade de conclusão

*A relação entre o tratamento e o resultado é real, ou é ruído?*

| # | Ameaça | Evidência | Grau | Situação |
| --- | --- | --- | --- | --- |
| **VC1** | **Poder.** A unidade de inferência de C3 é o nome, e só há 15 nomes. O teste primário passa com p = 0,022 | `conformidade`, C4 | **Alta** | Não mitigável nesta base. Dois ou três nomes a mais do lado do 8.8.8.8 derrubariam a H-a |
| **VC2** | **Dependência entre observações.** Rodadas a cada 10 s não são independentes | `conformidade`, C3 | **Alta** no E-2, **média** no E-1 | No E-1, a agregação por nome absorve a dependência. No E-2 a unidade pré-registrada (janela de 6 h) não existe, a rodada foi usada no lugar dela, e o IC sai mais estreito do que deveria — por isso o E-2 é exploratório |
| **VC3** | **Multiplicidade.** Muitas comparações possíveis | `testes_hipotese`, 1 | **Média** | Família primária declarada antes (H-a e H-c2), Holm dentro dela. As sensibilidades não levam correção e são lidas como robustez da direção, não como testes novos |
| **VC4** | **Eventos raros não observados.** 0 falhas em 1.500 consultas | `analise_rede-c`, 4 | **Baixa** | Não há teste de falhas, só descrição com IC de Wilson. Dez minutos não medem indisponibilidade |
| **VC5** | **Desvio de análise declarado.** A unidade do E-2 mudou depois de ver que só havia uma janela | `testes_hipotese`, 3 | **Média** | O desvio está escrito ao lado do resultado, e o resultado não entra em veredito nenhum |
| **VC6** *(nova)* | **Heterogeneidade dos nomes.** O efeito não é uniforme: o 1.1.1.1 perde em 3 dos 15 domínios, e `gnu.org` tem mediana de 153,3 ms no 1.1.1.1 contra 78,3 ms no 8.8.8.8 | `descritiva`, 3; `resultados/README`, G2 | **Média** | O teste por postos e a mediana por nome impedem que um nome fora da curva decida o resultado. Ainda assim, com n = 15 a composição da amostra pesa: trocar dois nomes de cache estável por dois de cauda longa muda o veredito (ver VC1). Uma coleta futura com os 180 domínios estratificados (L1) permitiria ler o efeito por estrato (S5) |
| **VC7** *(nova)* | **Análise feita por quem coletou, sem revisão independente.** Pela D14, um único participante executa os papéis A, B e C | `ProtocoloExperimental`, D14 | **Média** | Hipóteses, regras de decisão (R1, R2) e sensibilidades foram pré-registradas antes da coleta (Protocolo, 3), e todos os números saem de scripts versionados e conferidos pela CI. O que fica sem controle é a escolha de quais leituras destacar no texto. Mitigação: o relatório cita as sensibilidades que **derrubam** a H-a (S1, S2) com o mesmo destaque das que a mantêm |

## 2. Validade interna

*A diferença medida foi causada pelo fator que eu manipulei?*

| # | Ameaça | Evidência | Grau | Situação |
| --- | --- | --- | --- | --- |
| **VI1** | **Autoaquecimento do cache pelas próprias rodadas.** 81% das consultas do E-1 chegaram com a resposta da rodada anterior ainda em cache | S1 em `testes_hipotese`, 4 | **Alta** | Sem essas consultas, a H-a **não se sustenta** (p = 0,46). O efeito medido é, em boa parte, "quem guarda melhor o que eu acabei de pedir" |
| **VI2** | **Confusão com a distância de rede.** O Δ de −2,0 ms é da ordem da diferença de RTT entre os dois resolvedores (30,0 × 32,0 ms) | S2 em `testes_hipotese`, 4; `descritiva`, 5.1 | **Alta** | Descontado o RTT, o Δ deixa de ser distinguível de zero (Δ = −0,7 ms, IC [−2,0; +2,2], p = 0,93). Isso **não prova** que a vantagem é de rede: o RTT é uma única medida TCP por rodada, ruidosa (a diferença entre os dois varia de −12 a +8 ms no IQR), e subtraí-la soma esse ruído ao Δ — o IC alargado ainda contém o −2,0 original. Conclusão permitida: esta coleta **não separa** distância de tempo de servidor. Mitigação na definitiva: RTT por consulta e mais unidades (VC1) |
| **VI3** | **Troca de instância anycast.** 12 instâncias diferentes do 1.1.1.1 atenderam, e a instância mudou em 56 das 59 passagens de rodada | `descritiva`, 5.2 | **Alta** | Entre as 8 instâncias com 20 ou mais observações, a mediana vai de 13,6 a 15,8 ms — amplitude de 2,2 ms (maior menos menor mediana), **a mesma ordem do efeito**. É uma medida descritiva, sem teste, e a instância também se confunde com o subconjunto de domínios consultado na rodada. A sensibilidade S3 não cobre isso: ela compara o *sítio* (`gru`), que nunca mudou (`conformidade`, C14) |
| **VI4** | **O "resolvedor padrão" é um encaminhador.** A rede é de classe (b): o roteador guarda cache e repassa aos públicos | `ProtocoloExperimental`, 5.1 | **Alta** | A comparação "padrão × público" é "cache local × acesso direto", e está rotulada assim em todo lugar. Não é um resolvedor competindo com outro |
| **VI5** | **Pilha do cliente.** Versão de TLS e de HTTP afetam o custo medido do protocolo | `conformidade`, C12 | **Média** | No DoT a versão é registrada (TLS 1.3) e confere. No **DoH** deste lote não há registro de versão: não é possível afirmar que rodou em HTTP/2, como o plano exigia. **Mitigado para a coleta definitiva:** o coletor passou a gravar no DoH a versão HTTP, a versão TLS e os dois handshakes (Protocolo, V5) |
| **VI6** | **Bloco disperso no tempo.** As três consultas de um nome ficam até 1,8 s separadas, porque a ordem é sorteada sobre a rodada inteira | `conformidade`, C10 | **Baixa** | A rodada dura menos de dois segundos; a variação de rede nesse intervalo é pequena diante das diferenças medidas. **Mitigado para a coleta definitiva:** sorteio por bloco (Protocolo, R8) |
| **VI8** *(nova)* | **A instrumentação que gerou os dados não é a atual.** O coletor foi corrigido **depois** do lote `provisoria`: cadência (R8), sorteio por bloco (R8) e registro do DoH (V5) | Protocolo, R8 e V5; `conformidade`, C6, C10 e C12 | **Média** | Os resultados da S02 carregam os defeitos que essas correções resolvem (VI5, VI6, VI7). Quem rodar o coletor hoje **não** reproduz o lote analisado bit a bit, e uma coleta futura não pode ser somada a ele: a cadência e o intervalo mudam o autoaquecimento (VI1), que é o que derruba a H-a. A versão do coletor que gerou o lote está identificada no Git (commit da coleta, `Docs/Evidencias.md`) |
| **VI9** *(nova)* | **História: eventos externos durante a coleta.** Carga da rede doméstica, outros dispositivos no Wi-Fi e manutenção nos resolvedores podem coincidir com parte das rodadas | `descritiva`, 5 (covariáveis rodada a rodada) | **Baixa** no E-1 e no E-2 | Como os tratamentos de um bloco saem próximos e em ordem sorteada, um evento externo atinge os três resolvedores quase igualmente e se cancela no Δ pareado. O evento continua afetando o **nível** da latência, mas não a comparação |
| **VI7** | **Cadência acima do previsto.** Pico de 10 consultas por segundo em cada resolvedor público | `conformidade`, C6 | **Não quantificada** para o resultado, **alta** para a conduta | A carga pode ter afetado o resultado por três caminhos: (i) **cache** — a cadência alta aumenta o autoaquecimento (VI1), o fator que derruba a H-a na S1; (ii) **latência** — rajadas podem acionar limitação de taxa, filas ou priorização no resolvedor, no roteador ou no Wi-Fi; (iii) **instâncias** — a distribuição entre instâncias anycast (VI3) pode responder ao volume. Os dados não permitem demonstrar nem descartar esses efeitos: não houve sinal visível de limitação de taxa (0 falhas, 0 SERVFAIL, 0 REFUSED) e as medianas por rodada ficaram estáveis, mas não há condição com a cadência prevista para comparar. Mas a regra de ética do enunciado é de ritmo, e no pico ela não foi cumprida. **Corrigido no coletor:** no máximo 1 consulta/s por serviço, verificado em rodada real (menor intervalo 1,016 s; Protocolo, R8) |

## 3. Validade de construto

*O que eu medi é mesmo o conceito que eu queria medir?*

| # | Ameaça | Evidência | Grau | Situação |
| --- | --- | --- | --- | --- |
| **VK1** | **"Mais rápido" não é "melhor".** O estudo mede tempo e falha; não mede privacidade, filtragem, resistência a censura nem risco de concentração | Identificada na S02 (o Planejamento, seção 7, limita o Goal a desempenho e confiabilidade, mas não declara o que fica de fora) | **Alta** | É a falácia de McNamara. A recomendação final tem de ser escrita como *"mais rápido nestas redes, nesta semana, segundo estas métricas"*, com a lista do que ficou de fora |
| **VK2** | **O estado de cache de C3 é desconhecido.** Sem a zona do grupo (D1) não há C1 nem C2 | `conformidade`, C5 | **Alta** para a Q2 | A Q2 e a H-b ficam sem dado. O critério de autoaquecimento de S1 usa o TTL da consulta anterior como aproximação, porque o TTL autoritativo só existiria na zona própria |
| **VK3** | **Confiabilidade medida em 10 minutos.** A taxa de falha de consulta não captura indisponibilidade rara e grande | `analise_rede-c`, 4 | **Alta** para a Q4 | O incidente de 62 minutos de 14/07/2025 entra como contexto documental, não como dado. "0% de falha" significa "nada falhou nestes 10 minutos", e o IC de Wilson diz isso: até 0,64% |
| **VK4** | **Latência medida no cliente inclui o cliente.** O processamento em Python pesa mais no DoH (HTTP/2) que no Do53 | `PlanejamentoEPesquisa`, 10.7 (construto) | **Média** | Mesma máquina e mesmas bibliotecas em todos os tratamentos; a parcela do cliente é declarada como parte do custo do protocolo |
| **VK5** | **O E-2 roda num único nome de cache natural.** Parte do Δ pode ser recursão, não transporte | `conformidade`, C11; `ProtocoloExperimental`, V12 | **Média** | A comparação é dentro da mesma rodada e do mesmo nome, o que limita o viés, mas o E-2 não mede o que o desenho dizia que mediria |
| **VK7** *(nova)* | **O "resolvedor padrão" não é o do provedor.** Na `rede-c`, o DHCP entrega 8.8.8.8 e 1.1.1.1. O tratamento "padrão" passou a ser o roteador (R6-b, D14), que encaminha à Cloudflare | ficha de 28/11/2026; Protocolo, R6-b | **Alta** para a leitura "padrão × público" | O conceito do plano era "o resolvedor que a rede entrega ao usuário", tipicamente o do provedor. O que se mede é "o cache do roteador doméstico". O resultado do padrão não diz nada sobre resolvedores de provedor. Esta ameaça é o lado de construto da VI4 |
| **VK8** *(nova)* | **Viés de mono-operação.** Cada construto tem uma única operacionalização: uma rede, um nome no E-2, um cliente (`dnspython` em Python) e um tipo de registro (A) | `conformidade`, C1 e C11; Protocolo, 4 | **Média** | O resultado pode ser da operacionalização, e não do conceito. Por exemplo, "o custo do DoH" pode ser "o custo do DoH na implementação usada pelo `dnspython`". Uma coleta futura com o desenho atual manteria a mono-operação em rede, nome do E-2 e cliente |
| **VK9** *(nova)* | **Viés de mono-método.** Toda medida é tempo de relógio no cliente (`perf_counter`), sem medida independente do lado da rede (por exemplo, captura de pacotes) | `Sprint01/coleta/medidor.py` | **Baixa** | A resolução do relógio é muito menor que os efeitos medidos. O que não se pode fazer é separar com outra fonte o tempo de rede do tempo de cliente. A M11 (RTT) é a única aproximação, e ela é ruidosa (VI2) |
| **VK6** | **Taxa de falha de *consulta* não é *change failure rate*.** O vocabulário do Lab03 não se transfere | Identificada na S02; o termo é o do Lab03 (`Lab3/Docs/Artigo/03-Metodologia-CFR-Entrega.md`) | **Baixa** | O nome completo é usado em todo o relatório |

## 4. Validade externa

*Para onde esses resultados valem?*

| # | Ameaça | Evidência | Grau | Situação |
| --- | --- | --- | --- | --- |
| **VE1** | **Uma rede, por conveniência, em Wi-Fi, numa tarde de 24/11/2026** | `conformidade`, C1 e C2 | **Alta** | Não há réplica entre redes. A direção do efeito pode não se repetir em outro provedor, e não há como saber. **Fica sem solução na S02:** pela D14 (Protocolo, 8.1), não há coleta definitiva, e estes são os dados finais |
| **VE2** | **15 domínios do piloto, sem estratificação.** A amostra de C3 prevista tinha 180 nomes em três estratos | `conformidade`, C4 | **Alta** | Sem estratos, a sensibilidade S5 nem se aplica. A amostra não representa "os domínios que um usuário acessa" |
| **VE3** | **Só IPv4, só registros do tipo A, uma máquina.** | `ProtocoloExperimental`, 4 | **Média** | Limite de escopo declarado desde o desenho |
| **VE4** | **DoH medido por URL com IP** (`https://1.1.1.1/dns-query`), enquanto navegadores usam nomes que apontam para outros endereços | `PlanejamentoEPesquisa`, 9.8 e 10.7 (externa) | **Média** | Escolha deliberada, para manter o mesmo endereço anycast do Do53. O DoH medido não é exatamente o DoH que o usuário final usa |
| **VE5** | **Resultado de um instante da malha anycast.** As 12 instâncias são todas de São Paulo | `descritiva`, 5.2 | **Média** | Em outra cidade, outro provedor ou outro horário, o ponto de presença e a rota mudam |
| **VE6** *(nova)* | **Interação entre o local e o tratamento.** A vantagem de um resolvedor depende de onde ele tem PoP perto do provedor da rede. Com uma rede só, o efeito medido pode ser uma propriedade dessa combinação (provedor da `rede-c` × malha de cada resolvedor) | `conformidade`, C1; VI2 e VI3 | **Alta** | É o mecanismo pelo qual a VE1 importa: não é só "outra rede", é que o sinal do Δ pode inverter em um provedor com rota melhor para o Google. Só uma coleta em várias redes resolveria isso, e ela não foi feita (D14) |

---

## 5. O que ainda pode ser afirmado

A pergunta certa não é "o estudo tem ameaças?", e sim "o que sobra depois
delas?". Sobra isto:

| Afirmação | Sustentada? | Por quê |
| --- | --- | --- |
| Nesta rede e nestes 10 minutos, o 1.1.1.1 respondeu em mediana 2,0 ms abaixo do 8.8.8.8, com 71% de vitórias por bloco | **Sim** | É descrição do que foi medido, e o pareamento e a aleatorização (C8, C9, C10) valem |
| Essa vantagem vem do **resolvedor** | **Não se pode afirmar** | VI2 e VI3: ela é da ordem da diferença de RTT e da amplitude das medianas entre instâncias anycast (2,2 ms), e esta coleta não separa as três coisas. Também não se pode afirmar o contrário (que ela vem da rede) |
| O DNS cifrado custa caro ao **abrir** a conexão e quase nada depois | **Sim, como indício forte** | O efeito é de dezenas a centenas de ms contra ±5 ms, muito acima do ruído; mas é exploratório (VC2) |
| O custo extra do 8.8.8.8 no DoT está **associado** ao handshake TLS, e não ao handshake TCP | **Sim, como associação descritiva** | TCP de 29 contra 31 ms e TLS de 17 contra 69 ms, em 60 medidas de cada (`descritiva`, 4). Não isola a causa: o tempo de TLS mistura rede e processamento, e cadeia de certificados e retomada de sessão não foram medidas; vale para um nome, uma rede e um cliente; no DoH não há handshakes registrados |
| O resolvedor do roteador é "melhor" | **Não** | VI4: é cache local contra acesso direto, duas coisas diferentes |
| Algum resolvedor é mais confiável | **Não** | VK3: zero falha em 10 minutos não distingue ninguém |
| Isso vale para o Brasil, ou para outra rede | **Não** | VE1 e VE2 |

## 6. O que muda na coleta definitiva

Em ordem de impacto sobre as ameaças, e não de esforço:

1. **A zona DNS do grupo (D1)** mata a VK2 inteira e devolve a Q2 ao estudo.
   É a única pendência que muda o que o experimento é capaz de responder.
2. **Sete dias, três redes** atacam VE1, VC1 e VC2 de uma vez: trazem a janela
   de 6 h de volta como unidade, dão réplica entre redes e tiram o E-2 da
   condição de exploratório. **Não será feito na S02 (D14):** sem tempo para
   os 7 dias, VE1, VC1 e VC2 ficam como estão.
3. **Rodadas a cada 30 minutos**, como o desenho pedia, reduzem o
   autoaquecimento (VI1) — hoje a maior ameaça interna. **Não será feito na
   S02 (D14).**
4. **180 domínios estratificados** elevam o n do teste primário de 15 para 180
   (VC1 e VE2).
5. **Cadência de um bloco por segundo e sorteio da ordem dentro do bloco**
   resolvem VI7 e VI6 juntos. **Feito** (Protocolo, R8; 28/11/2026).
6. **Registrar a versão do HTTP e os handshakes do DoH** fecha a VI5 e permite
   decompor o custo do DoH como já se decompõe o do DoT. **Feito** (Protocolo,
   V5; 28/11/2026).
7. **Registrar a instância anycast em toda consulta, e não uma vez por rodada**,
   e estender a sensibilidade S3 da troca de *sítio* para a troca de
   *instância* (VI3).

Os itens 5 e 6 já estão no coletor. O item 7 é de instrumentação e continua
aberto. O item 4 (lista de 180 domínios, L1) está gerado em
[`../Sprint02/dominios/`](../Sprint02/dominios/README.md). Os itens 1 a 3
dependem de decisão do grupo e de calendário: o 1 não foi tomado (modo B), e
o 2 e o 3 não serão feitos na S02 (D14). O coletor já implementa 4 a 6
para uma coleta futura.

---

## 7. Limitações que permanecem após a execução

Uma **ameaça** é um motivo para duvidar de um resultado. Uma **limitação** é
algo que o estudo não pôde fazer e que nenhuma análise desta base corrige. Como
não houve coleta definitiva (D14), todas as limitações abaixo valem para os
resultados finais da S02. A última coluna diz se uma coleta futura com o
coletor e a lista atuais resolveria a limitação, o que serve de roteiro para
quem retomar o estudo.

| # | Limitação | De onde vem | Ameaças ligadas | Uma coleta futura de 7 dias resolveria? |
| --- | --- | --- | --- | --- |
| **L1** | **Uma única rede.** Não há réplica entre redes nem entre provedores | D13, D14 | VE1, VE6, VI3 | Só se for feita em várias redes |
| **L2** | **10 minutos de uma tarde.** Não há faixa horária, dia útil × fim de semana nem janela de 6 h | D13, D14 | VC2, VC5, VK3 | **Sim** |
| **L3** | **15 domínios escolhidos à mão, sem estratos** | D13 | VC1, VC6, VE2 | **Sim**: a lista de 180 domínios sorteados (L1 do protocolo) já existe |
| **L4** | **Rodadas a cada 10 s.** O próprio estudo aqueceu o cache dos resolvedores | D13 | VI1 | **Sim**: intervalo de 30 min |
| **L5** | **Sem cache controlado.** Sem a zona DNS do grupo, não há C1 nem C2 | D1 (modo B) | VK2 | **Não**: depende da zona, não da duração |
| **L6** | **E-2 com um nome de cache natural** (`google.com`) | D1, R7 | VK5, VK8 | Em parte: ganharia janelas de 6 h, mas continuaria com um nome |
| **L7** | **O "padrão" é um encaminhador doméstico.** Não há resolvedor de provedor no estudo | R6-b, D14 | VI4, VK7 | Só em outra rede |
| **L8** | **Um executor.** Coleta, análise e revisão feitas pela mesma pessoa | D14 | VC7 | **Não** |
| **L9** | **Escopo técnico estreito.** Só IPv4, só registros A, uma máquina, Wi-Fi, um cliente Python | Protocolo, 4 | VE3, VE4, VK4, VK8 | **Não**, por escolha de escopo |
| **L10** | **Só desempenho e falha.** Privacidade, filtragem e risco de concentração ficam de fora | Planejamento, 7 | VK1 | **Não**, por escolha de escopo |
| **L11** | **Instância anycast registrada uma vez por rodada** | seção 6, item 7 | VI3 | **Não**: o item continua aberto no coletor |
| **L12** | **Os dados vêm de uma versão anterior do coletor** | Protocolo, R8 e V5 | VI8 | Não se aplica: uma coleta nova seria outro lote, não somável a este |

## 8. Como as limitações afetam a interpretação

Para cada pergunta, o que o leitor pode e não pode tirar dos resultados da S02.

**Q1 / H-a (1.1.1.1 × 8.8.8.8, Do53).** A H-a é **sustentada** no teste
primário, se mantém em S3, S4 e S6 e cai em S1 (autoaquecimento) e S2 (RTT
descontado). Por VC1, VI1, VI2 e VI3 (limitações L1, L3 e L4), a leitura
correta é: "o 1.1.1.1 respondeu ≈ 2 ms mais rápido nesta rede, nestes 10
minutos, e esta coleta não consegue dizer se isso vem do resolvedor, da rota
ou do cache que o próprio estudo aqueceu". A frase "o 1.1.1.1 é mais rápido
que o 8.8.8.8", sem qualificador, **não** é sustentável. Mesmo que fosse
confirmada, uma diferença de ≈ 2 ms por resolução não se percebe em uso
(VK1): a recomendação prática é "os dois são equivalentes em latência nesta
rede", e não "use o 1.1.1.1".

**Comparação com o resolvedor padrão.** Por **L7**, todo resultado
"padrão × público" deve ser lido como "cache do roteador × acesso direto".
Ele mostra o valor de um cache local, não a qualidade de um resolvedor de
provedor, e não se transfere para redes em que o padrão é o resolvedor do
provedor.

**Q2 / H-b (cache controlado).** Sem resposta, por **L5**. O relatório deve
dizer que a pergunta foi **planejada e não executada**, e não que o efeito do
cache é nulo ou pequeno.

**Q3 / H-c (custo de DoT e DoH).** A diferença entre conexão nova (+48 a
+114 ms) e conexão reaproveitada (entre −1,3 e +2,1 ms) é grande o bastante
para resistir a VC2, e é o resultado mais robusto do estudo, **como indício**:
a unidade pré-registrada tem um único valor (L2), e por isso não há teste
confirmatório. Por **L6** e **VK8**, ele vale para um domínio e um cliente.
Generalizá-lo para "qualquer domínio" depende de supor que o custo do
transporte não depende do nome, o que é plausível mas não foi testado.

**Q4 (falhas).** "0 falhas" significa "nada falhou em 10 minutos" (VK3, L2).
Eventos raros e longos, como o incidente de 62 minutos de 14/07/2025, não têm
como aparecer numa janela dessas. A ausência de falha não é evidência de que
algum resolvedor seja mais confiável.

**Generalização (todas as perguntas).** Por **L1**, **L9** e **VE6**, nenhum
resultado se estende ao "Brasil" ou a "redes de acesso brasileiras", que é o
tema declarado do experimento. O estudo deve ser apresentado como **estudo
aleatorizado de um único local**, curto, e o tema como motivação, não como
alcance. A classificação revisada da pesquisa
([`PlanejamentoEPesquisa.md`](PlanejamentoEPesquisa.md), seção 8) usa o mesmo
enquadramento ("evidência preliminar, de alcance local").

## 9. Texto para o relatório final

*Seção de limitações e ameaças à validade, pronta para o relatório. Ela está
incorporada em [`RelatorioFinal.md`](RelatorioFinal.md), seção 4.3.*

> **Ameaças à validade e limitações.** Classificamos as ameaças segundo
> Wohlin et al. [R18] em quatro tipos.
>
> *Conclusão.* A unidade de inferência do teste primário é o domínio, e havia
> 15 domínios. A H-a foi sustentada com p = 0,022, perto do limite de
> decisão, e o efeito é heterogêneo: o 1.1.1.1 perde em 3 dos 15 domínios. As
> hipóteses, as regras de decisão e as análises de sensibilidade foram
> registradas antes da análise, e todos os números são gerados por scripts
> versionados. A análise, porém, foi conduzida pela mesma pessoa que coletou
> os dados. O E-2 tem uma única janela de 6 h, a unidade pré-registrada, e
> por isso é exploratório.
>
> *Interna.* Os tratamentos foram aplicados em blocos completos e em ordem
> sorteada, o que protege a comparação contra efeitos de ordem e de eventos
> externos. Três fatores, porém, se confundem com o efeito do resolvedor. O
> primeiro é o aquecimento do cache pelas próprias rodadas, feitas a cada
> 10 s: sem essas consultas, a H-a deixa de se sustentar. O segundo é a
> diferença de distância de rede: descontado o RTT, o Δ deixa de ser
> distinguível de zero. O terceiro é a troca de instância anycast, cuja
> variação é da mesma ordem do efeito. Por isso não atribuímos a diferença
> observada ao software do resolvedor.
>
> *Construto.* Medimos latência e falha de consulta no cliente, e não a
> "qualidade" do resolvedor. Privacidade, filtragem e concentração ficaram
> fora do estudo. O "resolvedor padrão" da rede estudada é o roteador
> doméstico, que guarda cache e encaminha à Cloudflare, e não um resolvedor de
> provedor. Sem uma zona DNS própria, o estado de cache das consultas não foi
> controlado, e a Q2 não foi respondida. O custo de DoT e DoH foi medido em um
> único domínio e com um único cliente.
>
> *Externa.* Todos os dados vêm de uma única rede doméstica em Wi-Fi, durante
> cerca de 10 minutos de uma tarde, com IPv4 e registros A, atendida por
> instâncias anycast de São Paulo. A vantagem de um resolvedor depende da rota
> entre o provedor e os pontos de presença de cada serviço, e pode inverter em
> outra rede. Os resultados valem para essa rede e esse momento e não devem
> ser generalizados para redes brasileiras.
>
> *Impacto na interpretação.* O resultado mais robusto é o custo de abrir
> conexões cifradas (dezenas a centenas de ms), contra um custo próximo de
> zero com conexão reaproveitada. A vantagem do 1.1.1.1 sobre o 8.8.8.8 em
> Do53 é pequena (≈ 2 ms), imperceptível em uso e não separável da rota e do
> cache. A ausência de falhas não distingue os resolvedores em confiabilidade.

---

**Referência.** [R18] WOHLIN, Claes et al. *Experimentation in Software
Engineering*. Berlin: Springer, 2012. As demais referências citadas estão em
[`PlanejamentoEPesquisa.md`](PlanejamentoEPesquisa.md), seção 12.
