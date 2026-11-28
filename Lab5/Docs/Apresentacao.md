# Lab05 — Rascunho da apresentação (10 minutos)

**Issue 09 · Participante C · 28/11/2026**

Roteiro slide a slide, com o tempo de cada um e a fala resumida. Os números
vêm de [`RelatorioFinal.md`](RelatorioFinal.md) e dos arquivos gerados em
[`../Sprint02/resultados/`](../Sprint02/resultados/README.md). Os gráficos são
os SVG versionados em `Sprint02/resultados/graficos/`.

| # | Slide | Tempo | Acumulado |
| --- | --- | --- | --- |
| 1 | Título | 0:20 | 0:20 |
| 2 | O software e por que ele importa | 0:50 | 1:10 |
| 3 | Pergunta de pesquisa e hipóteses | 0:50 | 2:00 |
| 4 | Desenho do experimento | 1:10 | 3:10 |
| 5 | As sete categorias da pesquisa | 0:50 | 4:00 |
| 6 | O que foi coletado | 0:40 | 4:40 |
| 7 | Q1 — quem responde mais rápido | 1:00 | 5:40 |
| 8 | A diferença resiste? | 0:50 | 6:30 |
| 9 | Q3 — o custo do DNS cifrado | 1:00 | 7:30 |
| 10 | Impacto para usuários e empresas | 0:50 | 8:20 |
| 11 | Ameaças à validade e limitações | 0:50 | 9:10 |
| 12 | Conclusões e recomendações | 0:50 | 10:00 |
| — | Perguntas | — | — |

Ritmo de referência: ≈ 130 palavras por minuto. As falas abaixo somam ≈ 530
palavras (≈ 4 minutos de leitura corrida). O resto do tempo vai para a leitura
dos gráficos e das tabelas na tela, e cada fala pode crescer um pouco no
ensaio sem estourar os 10 minutos.

---

### 1. Título (0:20)

**Na tela:** "1.1.1.1 é mesmo mais rápido? Um experimento com resolvedores DNS
públicos numa rede brasileira". Lab05 · Laboratório de Experimentação de
Software · grupo · data.

**Fala:** "Nosso Lab05 mediu, numa rede doméstica real, se o resolvedor DNS da
Cloudflare entrega o que promete e quanto custa usar DNS cifrado."

### 2. O software e por que ele importa (0:50)

**Na tela:**
- 1.1.1.1: resolvedor DNS público da Cloudflare, desde 2018; Do53, DoT e DoH.
- 1,9 trilhão de consultas por dia (declarado pelo operador).
- Brasil: 7,5% dos usuários amostrados usam o 1.1.1.1; 24,1% o Google (APNIC, 16/11/2026).
- 14/07/2025: 62 minutos fora do ar para a maioria dos usuários.

**Fala:** "Todo acesso a um site começa com uma resolução DNS. A Cloudflare diz
que o 1.1.1.1 é o mais rápido, mas mede de fora, com pontos de monitoramento
pelo mundo. No Brasil, cerca de 12 milhões de pessoas usam esse serviço e 38
milhões usam o do Google. A pergunta é se a promessa vale na rede de quem
escolhe."

### 3. Pergunta de pesquisa e hipóteses (0:50)

**Na tela:**
- **RQ:** o 1.1.1.1 resolve mais rápido e com menos variabilidade que o 8.8.8.8 e
  que o DNS padrão da rede? Quanto DoT e DoH acrescentam, com conexão nova e
  reaproveitada?
- H-a: 1.1.1.1 mais rápido que 8.8.8.8 em Do53.
- H-b: o padrão vence com cache quente e perde com recursão.
- H-c: conexão nova custa dezenas de ms; reaproveitada, poucos ms (margem de ±5 ms).

**Fala:** "Desdobramos a pergunta com GQM em quatro perguntas: latência,
efeito do cache, custo do DNS cifrado e confiabilidade. As hipóteses e as
regras de decisão foram registradas antes de olhar os dados."

### 4. Desenho do experimento (1:10)

**Na tela:**
- 3 tratamentos: Cloudflare (1.1.1.1), Google (8.8.8.8), DNS padrão (o roteador).
- E-1: os 3 resolvedores em Do53, 5 domínios por rodada.
- E-2: 2 públicos × Do53, DoT e DoH × conexão nova e reaproveitada.
- Blocos completos: todo domínio recebe todos os tratamentos na mesma rodada, em ordem sorteada.
- Unidade de inferência: o domínio. Wilcoxon pareado, Holm, bootstrap por conglomerado.
- Validação da rede: o padrão encaminha? a porta 53 é interceptada?

**Fala:** "É um experimento controlado de campo. Em cada rodada, cada domínio
é consultado em todos os resolvedores, em ordem sorteada, e a comparação é
sempre dentro do bloco. Antes de coletar, validamos a rede: descobrimos que o
DNS padrão era o roteador, que guarda cache e encaminha para a Cloudflare.
Então 'padrão contra público' aqui significa 'cache local contra acesso direto'."

### 5. As sete categorias da pesquisa (0:50)

**Na tela:**

| Categoria | Classificação |
| --- | --- |
| Natureza | Aplicada |
| Objetivos | Explicativa (Q1); exploratória (Q3, Q4) |
| Abordagem | Quantitativa |
| Procedimentos | Experimental, com apoio documental |
| Temporalidade | Transversal com medidas repetidas |
| Controle | Experimento de campo, blocos aleatorizados, um único local |
| Nível de evidência | Preliminar, de alcance local |

**Fala:** "Revisamos a classificação contra o que foi executado. Duas mudaram:
a temporalidade, porque a coleta durou 10 minutos e não 7 dias, e o nível de
evidência, que rebaixamos para preliminar."

### 6. O que foi coletado (0:40)

**Na tela:**
- Planejado: 3 redes, 7 dias, 180 domínios, ≈ 64 mil consultas por rede.
- Executado: 1 rede, 24/11/2026, 10 minutos, 60 rodadas, 15 domínios, **1.500 consultas, 0 falhas**.
- Q2 sem dados: faltou a zona DNS própria.

**Fala:** "Com um só participante na S02, a base final ficou numa coleta curta
de uma rede. É o que limita tudo o que vem a seguir, e vamos dizer isso em cada
resultado."

### 7. Q1 — quem responde mais rápido (1:00)

**Na tela:** gráfico G1 (ECDF) e a tabela:

| Resolvedor | Mediana | p95 |
| --- | --- | --- |
| padrão (roteador) | **3,4 ms** | 25,1 ms |
| 1.1.1.1 | 14,3 ms | 144,8 ms |
| 8.8.8.8 | 16,5 ms | 133,8 ms |

- Friedman p = 2,8 × 10⁻⁵; 1.1.1.1 − 8.8.8.8 = **−2,0 ms** (p Holm = 0,022); vence em 12 de 15 domínios.

**Fala:** "O roteador ganha de todos porque responde do próprio cache. Entre
os públicos, o 1.1.1.1 é 2 ms mais rápido na mediana, com significância
estatística e vencendo em 12 de 15 domínios. Mas repare na cauda: ali o Google
é melhor."

### 8. A diferença resiste? (0:50)

**Na tela:** gráfico G5 (sensibilidade).
- Sem as consultas que o próprio estudo aqueceu (81%): Δ = −1,1 ms, p = 0,46.
- Descontando a distância de rede (RTT 30 × 32 ms): Δ = −0,7 ms, p = 0,93.

**Fala:** "Aqui está a parte honesta. Com rodadas a cada 10 segundos, 81% das
consultas encontraram o cache que nós mesmos tínhamos aquecido. Sem elas, a
diferença some. Descontando a distância de rede, também some. Então a H-a é
sustentada no teste principal, mas não dá para dizer que a vantagem é do
resolvedor."

### 9. Q3 — o custo do DNS cifrado (1:00)

**Na tela:** gráfico G3 e a tabela:

| | DoT nova | DoH nova | Reaproveitada |
| --- | --- | --- | --- |
| 1.1.1.1 | +57 ms | +48 ms | −1,3 a +0,9 ms |
| 8.8.8.8 | +114 ms | +107 ms | −0,8 a +2,1 ms |

- Handshake TLS: 17 ms (1.1.1.1) × 69 ms (8.8.8.8).

**Fala:** "Este é o achado mais forte. Abrir uma conexão cifrada custa de 50 a
110 ms. Reaproveitá-la custa praticamente nada. E é aqui que a escolha do
resolvedor pesa: o handshake TLS do Google levou quatro vezes mais. A diferença
entre os dois passa de 2 ms para quase 60."

### 10. Impacto para usuários e empresas (0:50)

**Na tela:**
- Trocar 8.8.8.8 por 1.1.1.1 em Do53: **2 a 4 ms por página**, imperceptível (limite de ≈ 100 ms).
- DNS cifrado no navegador (conexão reaproveitada): custo ≈ 0.
- Cliente que reconecta com frequência: ≈ 57 ms por reconexão a favor do 1.1.1.1.
- Cache local no roteador: ≈ 10 ms por resolução.
- Contra indisponibilidade: secundário de outro operador.

**Fala:** "Traduzindo: para quem navega, trocar de resolvedor não muda nada
perceptível. Ligar o DNS cifrado no navegador também não pesa. Para empresas
que desenvolvem com DoH, a lição é reaproveitar conexões. E as 21 mil horas
por dia que daria somar os 2 ms de todos os brasileiros são uma soma de
fragmentos que ninguém percebe."

### 11. Ameaças à validade e limitações (0:50)

**Na tela:**
- Conclusão: 15 domínios; p = 0,022 perto do limite; análise por quem coletou.
- Interna: cache aquecido pelo estudo; distância de rede; troca de instância anycast.
- Construto: o "padrão" é um roteador doméstico; só latência e falha.
- Externa: uma rede, Wi-Fi, 10 minutos, São Paulo.

**Fala:** "As ameaças mais sérias são internas: três coisas se confundem com o
efeito do resolvedor. E a externa é óbvia: uma rede, 10 minutos. Nada disso
vale para 'o Brasil'."

### 12. Conclusões e recomendações (0:50)

**Na tela:**
- Em Do53, 1.1.1.1 e 8.8.8.8 são equivalentes na prática.
- O que encarece o DNS cifrado é abrir a conexão, não cifrar.
- Um cache local vale mais que trocar de resolvedor.
- Próximo passo: 7 dias, várias redes, 180 domínios, zona própria (instrumento pronto).

**Fala:** "Respondendo à pergunta: na rede estudada, o 1.1.1.1 foi um pouco
mais rápido que o Google, mas por uma margem imperceptível e sem causa
estabelecida, e o roteador foi o mais rápido de todos. O DNS cifrado é barato
quando a conexão é reaproveitada. Para responder à pergunta como ela foi
formulada, falta a coleta completa, e o instrumento já está pronto. Obrigado."

---

## Checagem do rascunho

- [x] Software e relevância (slide 2)
- [x] Pergunta de pesquisa (slide 3)
- [x] Metodologia (slides 4 e 6)
- [x] Sete categorias (slide 5)
- [x] Resultados e gráficos principais (slides 7 a 9: G1, G5, G3)
- [x] Conclusões e impacto (slides 10 e 12)
- [x] Ameaças e limitações (slide 11)
- [x] 10 minutos (tabela de tempos)
- [ ] Ensaio cronometrado **[Pendente]**
