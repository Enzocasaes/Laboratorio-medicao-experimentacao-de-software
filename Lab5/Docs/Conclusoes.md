# Lab05 — Conclusões e resposta à pergunta de pesquisa

**Issue 08 · Participante C · 28/11/2026**

As conclusões abaixo se apoiam nos resultados gerados da base validada (lote
`provisoria`: `rede-c`, 24/11/2026, 60 rodadas, 1.500 consultas) e levam em
conta as limitações consolidadas em
[`AmeacasAValidade.md`](AmeacasAValidade.md). Cada número aponta para o
arquivo de onde vem.

---

## 1. Revisão dos resultados descritivos

Fonte: [`analise_rede-c.md`](../Sprint02/resultados/analise_rede-c.md), seção 1,
e [`descritiva.md`](../Sprint02/resultados/descritiva.md).

**E-1, Do53, 15 domínios, 300 consultas por resolvedor:**

| Resolvedor | Mediana (ms) | p95 (ms) | IQR (ms) | IQR/mediana | RTT mediano (ms) | Falhas |
| --- | --- | --- | --- | --- | --- | --- |
| 1.1.1.1 | 14,3 | 144,8 | 4,4 | 0,31 | 30,0 | 0 |
| 8.8.8.8 | 16,5 | 133,8 | 5,7 | 0,34 | 32,0 | 0 |
| padrão (roteador) | 3,4 | 25,1 | 4,0 | 1,20 | 16,1 | 0 |

**E-2, `google.com`, 60 consultas por célula (mediana, ms):**

| Resolvedor | Do53 | DoT nova | DoT reaproveitada | DoH nova | DoH reaproveitada |
| --- | --- | --- | --- | --- | --- |
| 1.1.1.1 | 14,2 | 70,9 | 13,9 | 64,1 | 14,7 |
| 8.8.8.8 | 15,0 | 131,1 | 14,7 | 122,4 | 17,3 |

O que a descritiva já mostra:

- Os dois públicos estão na mesma faixa (14 a 17 ms), e as distribuições se
  cruzam na cauda: o p95 do 8.8.8.8 é **menor** que o do 1.1.1.1.
- As consultas acima de 100 ms (7% no 1.1.1.1 e 9% no 8.8.8.8) ficam em geral
  entre 100 e 300 ms, o que é compatível com recursões (respostas fora do cache). Por isso o teste é por postos e a
  unidade é o nome: `gnu.org` sozinho tem mediana de 153 ms no 1.1.1.1.
- O padrão responde metade das consultas em até 3,4 ms: tempo compatível com
  respostas servidas pelo cache do roteador, na rede local.
- Com conexão nova, o DNS cifrado custa de 4 a 9 vezes o Do53. Com conexão
  reaproveitada, custa praticamente o mesmo.

## 2. Revisão dos testes estatísticos

Fonte: [`testes_hipotese.md`](../Sprint02/resultados/testes_hipotese.md).

| Teste | Resultado |
| --- | --- |
| Friedman, 3 resolvedores, 15 nomes | Q = 20,9; gl = 2; **p = 2,8 × 10⁻⁵**; W de Kendall = 0,70 (ordem: padrão, 1.1.1.1, 8.8.8.8) |
| Wilcoxon 1.1.1.1 − 8.8.8.8 | Δ = **−2,0 ms** (IC [−3,1; −1,2]); p (Holm) = **0,022**; r = 0,59; δ de Cliff = +0,64; 71% de vitórias; 12 de 15 nomes a favor |
| Wilcoxon 1.1.1.1 − padrão | Δ = **+10,4 ms** (IC [+9,3; +11,4]); p (Holm) = 0,0002; r = 0,87; 14% de vitórias do 1.1.1.1 |
| Sensibilidade da H-a | mantida em S3, S4 e S6; **cai em S1** (sem consultas autoaquecidas: Δ = −1,1, p = 0,46) e **em S2** (RTT descontado: Δ = −0,7, p = 0,93) |
| E-2 confirmatório | **não testável**: a unidade (janela de 6 h) tem um único valor |
| E-2 exploratório (rodada como unidade) | conexão nova: +48 a +114 ms, p < 10⁻¹⁰; conexão reaproveitada: −1,3 a +2,1 ms, IC dentro de ±5 ms nos quatro casos |

## 3. Comparação dos três tratamentos

| | Cloudflare DNS (1.1.1.1) | Google Public DNS (8.8.8.8) | DNS padrão (roteador) |
| --- | --- | --- | --- |
| **Latência típica em Do53** | 14,3 ms | 16,5 ms | **3,4 ms** |
| **Posição** | 2º | 3º | 1º (W = 0,70: os nomes concordam) |
| **Cauda (p95)** | 144,8 ms | **133,8 ms** | 25,1 ms |
| **Dispersão relativa** | 0,31 | 0,34 | 1,20 (picos quando o roteador precisa encaminhar) |
| **DoT/DoH com conexão nova** | +48 a +57 ms | +107 a +114 ms | não oferece |
| **Handshake TLS** | **17 ms** | 69 ms | — |
| **Conexão reaproveitada** | ≈ Do53 | ≈ Do53 | — |
| **Falhas** | 0 / 600 | 0 / 600 | 0 / 300 |

**Interpretação das diferenças.**

1. **Padrão × públicos.** O roteador é o mais rápido por uma razão estrutural,
   e não por ser um resolvedor melhor: ele está a um salto de distância e
   guarda cache, e quando não tem a resposta encaminha a um dos públicos (a
   rede é classe (b)). A diferença de 10 ms mede o **valor de um cache
   local**, e não o resolvedor de um provedor.
2. **1.1.1.1 × 8.8.8.8 em Do53.** A diferença é **consistente** (o 1.1.1.1
   ganha em 71% dos blocos e em 12 de 15 nomes), mas **pequena** (2 ms) e do
   mesmo tamanho da diferença de RTT até os dois (30 × 32 ms) e da amplitude das medianas entre instâncias anycast do 1.1.1.1 (2,2 ms: maior
   menos menor mediana entre as 8 instâncias com ≥ 20 consultas no E-1;
   `descritiva`, 5.2). Esta coleta não separa o que é
   tempo de servidor do que é rota ou cache. Na cauda, o 8.8.8.8 se sai melhor.
3. **1.1.1.1 × 8.8.8.8 no DNS cifrado.** Aqui a diferença deixa de ser pequena:
   com conexão nova, o 8.8.8.8 custa o dobro. No DoT, os dados associam essa
   diferença ao handshake TLS (69 × 17 ms), com handshake TCP semelhante (31 ×
   29 ms); a associação não isola a causa, e no DoH os handshakes não foram
   registrados.

## 4. Hipóteses

| Hipótese | Previsão | Resultado | Discussão |
| --- | --- | --- | --- |
| **H-a** (primária) | em Do53, o 1.1.1.1 tem mediana menor que o 8.8.8.8 | **Sustentada** pela regra R1 (p Holm = 0,022, sinal previsto) | o suporte é **frágil**: some sem as consultas que o próprio estudo aqueceu (S1) e com o RTT descontado (S2); n = 15 nomes, e dois ou três nomes do outro lado inverteriam o veredito |
| **H-b** | o padrão é o mais rápido com cache quente e perde a vantagem com recursão | **Não testável** (sem C1 e C2) | o padrão foi o mais rápido em C3, o que é **compatível** com a primeira metade da hipótese; a segunda metade não pôde ser vista |
| **H-c1** | com conexão nova, DoT e DoH custam dezenas de ms a mais | **Não testável** confirmatoriamente; **indício forte a favor** | +48 a +114 ms, o protocolo cifrado com conexão nova perdeu do Do53 em 239 de 240 pares |
| **H-c2** (primária) | com conexão reaproveitada, o custo cai para poucos ms | **Não testável** confirmatoriamente; **indício a favor** | os quatro IC exploratórios cabem em ±5 ms; o DoH do 8.8.8.8 é o mais próximo do limite (+4,2 ms) |

## 5. Resposta à pergunta de pesquisa

> **RQ.** Na rede de acesso doméstica avaliada pelo grupo (rede-c), o resolvedor
> público 1.1.1.1 resolve nomes mais rápido e com menor variabilidade do que o
> Google Public DNS (8.8.8.8) e o resolvedor padrão da rede? Quanto de latência
> os protocolos cifrados (DoT e DoH) acrescentam em relação ao DNS tradicional
> (Do53), com conexão nova e com conexão reaproveitada?

Na versão pré-registrada, a RQ falava das "redes de acesso brasileiras usadas
pelo grupo", no plural. Como a coleta cobriu uma única rede, a RQ é apresentada
aqui com o escopo efetivamente observado, como no relatório final.

**Resposta, na rede estudada (`rede-c`, 10 minutos de 24/11/2026):**

1. **Contra o 8.8.8.8: sim, mas por pouco e sem causa estabelecida.** Em Do53,
   o 1.1.1.1 respondeu 2,0 ms mais rápido na mediana, com diferença
   estatisticamente significativa pelo critério pré-registrado. A
   variabilidade relativa é praticamente a mesma (IQR/mediana de 0,31 × 0,34),
   e na cauda o 8.8.8.8 foi melhor. A vantagem não resiste a todas as análises de
   sensibilidade (deixa de ser distinguível de zero na S1 e na S2) e não pode
   ser atribuída ao resolvedor.
2. **Contra o resolvedor padrão: não.** O roteador da rede, que guarda cache e
   encaminha aos públicos, foi 10,4 ms mais rápido que o 1.1.1.1. O 1.1.1.1 só
   tem menor variabilidade relativa que ele (0,31 × 1,20), porque o roteador
   tem picos quando precisa encaminhar.
3. **Custo do DNS cifrado:** com **conexão nova**, DoT e DoH acrescentam de
   48 a 57 ms no 1.1.1.1 e de 107 a 114 ms no 8.8.8.8. Com **conexão
   reaproveitada**, acrescentam entre −1,3 e +2,1 ms, ou seja, praticamente
   nada. Esses números são exploratórios.

A resposta **não** se estende a "redes de acesso brasileiras": o estudo cobriu
uma rede, durante 10 minutos. A pergunta, para outras redes, segue em aberto.

## 6. Principais achados

1. **O custo do DNS cifrado aparece ao abrir a conexão, e não ao reaproveitá-la.** É o achado
   mais robusto: um efeito de dezenas a centenas de milissegundos contra ±2 ms,
   em 240 pares de cada lado.
2. **No DNS cifrado, a escolha do resolvedor pesa mais de 25 vezes o que pesa em Do53.**
   A diferença entre os públicos vai de 2 ms para ≈ 57 ms com conexão nova;
   no DoT, os dados a associam ao handshake TLS, sem isolar a causa.
3. **Em Do53, 1.1.1.1 e 8.8.8.8 são equivalentes na prática.** A diferença
   medida é de 2 ms, frágil e inferior a qualquer limite de percepção.
4. **Um cache local vale mais que trocar de resolvedor.** O roteador respondeu
   em 3,4 ms; os públicos, em 14 a 17 ms.
5. **O desenho do experimento importa tanto quanto o resultado.** Com rodadas a
   cada 10 s, 81% das consultas encontraram o cache aquecido pelo próprio
   estudo. A sensibilidade S1 mostrou que a conclusão da H-a depende disso.

## 7. O que os resultados significam para quem usa os serviços

- **Usuário doméstico:** não vale trocar 8.8.8.8 por 1.1.1.1, ou o contrário,
  esperando navegar mais rápido. A diferença por página fica entre 2 e 4 ms
  ([`Impacto.md`](Impacto.md), 4.1). Se for escolher entre os dois, os critérios
  que pesam são outros (privacidade, filtragem), e este estudo não os mediu.
- **Quem liga o DNS cifrado no navegador:** pode ligar sem medo de lentidão. O
  navegador reaproveita a conexão, e o custo depois da primeira consulta é de
  ±2 ms.
- **Quem administra uma rede pequena:** manter o roteador ou um encaminhador
  local como DNS dos aparelhos aproveita o cache local (nesta rede, o roteador respondeu ≈ 10 ms mais rápido
  que o 1.1.1.1, em mediana) e não impede usar um público como upstream. Configurar
  um secundário de outro operador protege contra indisponibilidades como a de
  14/07/2025.
- **Quem desenvolve aplicações com DoH ou DoT:** reaproveitar a conexão evita
  de 50 a 110 ms por consulta. Ao escolher o provedor, meça o handshake na rede
  dos usuários.

## 8. Limitações consideradas nas conclusões

| Conclusão | Limitação que a restringe | Como a conclusão foi escrita |
| --- | --- | --- |
| H-a sustentada | n = 15 nomes (VC1); autoaquecimento (VI1); RTT (VI2); anycast (VI3) | "sustentada, mas frágil"; sem atribuir a causa ao resolvedor |
| Padrão mais rápido | o padrão é um encaminhador doméstico (VI4, VK7) | "valor de um cache local", não "resolvedor do provedor" |
| Custo do DNS cifrado | unidade com 1 valor (VC2); um nome (VK5); um cliente (VK8) | "indício", não "confirmado" |
| Falhas | 10 minutos (VK3) | "não distingue os resolvedores" |
| Tudo | uma rede, Wi-Fi, uma tarde (VE1, VE6) | "na rede estudada", nunca "no Brasil" |
| Tudo | picos de carga acima do limite combinado (VI7) | ameaça não quantificada; nenhuma conclusão depende de supor que a carga não teve efeito |
| Handshake TLS | uma rede, um nome, um cliente; DoH sem handshakes (VI5) | "os dados associam", não "a causa está" |

Para estender a resposta a outras redes, falta coletar em várias redes, em
diferentes dias e horários, com uma amostra maior de domínios sorteada e uma
zona DNS do grupo para a Q2.
O instrumento e a lista já estão prontos
([`Reproducao.md`](Reproducao.md), seção 5).
