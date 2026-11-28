# Lab05 — Documentação técnica e reprodução do experimento

**Issue 05 · Participante B · 28/11/2026**

Este guia permite que outra pessoa entenda o experimento e o reproduza nas
condições documentadas. Há três níveis de reprodução, e eles não prometem a
mesma coisa:

| Nível | O que reproduz | Resultado esperado | Seção |
| --- | --- | --- | --- |
| **A. Análise** | os resultados a partir dos dados versionados | **idênticos**, byte a byte (a CI faz isso a cada push) | 3 |
| **B. Coleta nas mesmas condições** | o procedimento do lote analisado, numa rede sua | dados **novos**, comparáveis em desenho, não em valores | 4 |
| **C. Coleta pelo protocolo completo** | o desenho de 7 dias que a S02 não executou | um lote `definitiva` | 5 |

Os dados e a origem de cada arquivo estão em [`Evidencias.md`](Evidencias.md),
e a metodologia, em [`Metodologia.md`](Metodologia.md).

---

## 1. Requisitos do ambiente

| Item | Para a análise (A) | Para a coleta (B e C) |
| --- | --- | --- |
| Sistema | qualquer um com Python | Windows 10/11, macOS ou Linux |
| Python | ≥ 3.10, só biblioteca padrão | ≥ 3.10 com OpenSSL e TLS 1.3. **No macOS, não usar o Python do sistema** (LibreSSL negocia TLS 1.2 e distorce o custo do DoT; piloto 2) |
| Bibliotecas | nenhuma | as de [`Sprint01/coleta/requirements.txt`](../Sprint01/coleta/requirements.txt), com versões fixadas (dnspython 2.9.2, httpx2 2.16.2, h2 4.4.1 e dependências) |
| Rede | não precisa | acesso de saída às portas 53 (UDP/TCP), 443 e 853 de 1.1.1.1 e 8.8.8.8; consulta DNS ao serviço IP-to-ASN da Team Cymru (`origin.asn.cymru.com`) para a ficha |
| Relógio | — | sincronizado por NTP |
| Energia | — | máquina na tomada, sem suspender durante a coleta |
| Interferências | — | **VPN desligada**; nenhum software que intercepte DNS (filtro de antivírus, AdGuard, Pi-hole local) |
| Conexão | — | cabo de preferência. O lote analisado foi em Wi-Fi; registre qual usou |

### 1.1 Montar o ambiente de coleta

Sempre a partir da pasta `Lab5/`:

```bash
# Windows
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r Sprint01\coleta\requirements.txt
.venv\Scripts\python.exe Sprint01\coleta\ambiente.py

# macOS / Linux
python3 -m venv .venv
.venv/bin/python -m pip install -r Sprint01/coleta/requirements.txt
.venv/bin/python Sprint01/coleta/ambiente.py
```

Só siga se aparecer `Ambiente aprovado para a coleta`. O `ambiente.py` aborta
se o Python não tiver TLS 1.3 ou se alguma biblioteca estiver em outra versão.
Nos comandos abaixo, `python` é o executável da `.venv`.

## 2. Ferramentas utilizadas

| Ferramenta | Versão | Para quê |
| --- | --- | --- |
| Python | 3.14.0 na coleta; 3.12 na CI | coleta e análise |
| OpenSSL | 3.0.18 | TLS 1.3 do DoT e do DoH |
| dnspython | 2.9.2 (`[doh]`) | montar e enviar as consultas Do53, DoT e DoH [R14] |
| httpx2, httpcore2, h2 | 2.16.2, 2.16.2, 4.4.1 | cliente HTTP/2 do DoH |
| `time.perf_counter()` | biblioteca padrão | cronômetro de cada consulta |
| Team Cymru IP-to-ASN | serviço público [R41] | identificar o AS dos upstreams na ficha da rede |
| Tranco | lista `947L2` [R16][R40] | sortear os 180 domínios (só nível C) |
| Biblioteca padrão do Python | — | toda a estatística (Friedman, Wilcoxon, Holm, bootstrap, Wilson, Cliff), sem NumPy nem SciPy |
| SciPy | opcional | conferência da estatística própria nos testes, quando instalado |
| GitHub Actions | `.github/workflows/testes.yml` | reprodução automática da análise |
| PowerShell | 5.1 | `Sprint02/coletar_rede.ps1` (coleta de 7 dias no Windows) |

Scripts do repositório e o papel de cada um: [`Evidencias.md`](Evidencias.md),
seção 3.4.

## 3. Nível A — reproduzir a análise

Não precisa de rede nem de bibliotecas externas. A partir de `Lab5/`:

```bash
# 1. a base confere com o bruto (SHA-256 do manifesto)
python Sprint02/consolidar_base.py --verificar

# 2. a base validada confere com a base
python Sprint02/validar_base.py --verificar

# 3. regenerar cada resultado numa pasta temporária e comparar com o versionado
python Sprint01/coleta/analise.py Sprint02/base_validada/consultas.csv.gz --lote provisoria --md /tmp/analise_rede-c.md
diff Sprint02/resultados/analise_rede-c.md /tmp/analise_rede-c.md

python Sprint02/inferencia.py --saida /tmp/inf
diff Sprint02/resultados/testes_hipotese.md /tmp/inf/testes_hipotese.md
diff Sprint02/resultados/inferencia.json   /tmp/inf/inferencia.json

python Sprint02/graficos.py --inferencia /tmp/inf/inferencia.json --saida /tmp/graf
diff -r Sprint02/resultados/graficos /tmp/graf

python Sprint02/descritiva.py   --saida /tmp/b
python Sprint02/conformidade.py --saida /tmp/b
diff Sprint02/resultados/descritiva.md                /tmp/b/descritiva.md
diff Sprint02/resultados/conformidade_metodologica.md /tmp/b/conformidade_metodologica.md

# 4. testes automáticos
python -m unittest discover -s Sprint01/testes -v
python -m unittest discover -s Sprint02/testes -v
```

Nenhum `diff` deve mostrar diferença. O bootstrap usa semente fixa (42), e a
base validada é gerada de forma determinística. No Windows, use
`$env:PYTHONUTF8 = "1"` antes de imprimir no terminal (os relatórios têm `Δ`)
e troque `/tmp` por `$env:TEMP`.

## 4. Nível B — coletar nas mesmas condições do lote analisado

### 4.1 Configuração dos servidores DNS

| Tratamento | Endereço | Do53 | DoT | DoH | Observações |
| --- | --- | --- | --- | --- | --- |
| Cloudflare DNS | `1.1.1.1` | porta 53, UDP | porta 853, SNI `cloudflare-dns.com` | `POST https://1.1.1.1/dns-query`, HTTP/2 | instância identificada por `id.server` (CHAOS TXT) [R1][R4] |
| Google Public DNS | `8.8.8.8` | porta 53, UDP | porta 853, SNI `dns.google` | `POST https://8.8.8.8/dns-query`, HTTP/2 | sem identificador de instância usado (P1) |
| DNS padrão | o da sua rede (ver abaixo) | porta 53, UDP | — | — | um único por rede, sempre passado explicitamente |

**Parâmetros de toda consulta** (D6): tipo A; EDNS0 com 1.232 bytes, sem o bit
DO; timeout de 2 s, uma tentativa; `TCP_NODELAY`; TLS 1.3; consulta direto ao
IP, sem o cache do sistema operacional. Nada disso se configura na máquina: o
coletor envia as consultas diretamente. **Não** é preciso trocar o DNS do
sistema, e não se deve fazê-lo durante a coleta.

**Como escolher o `padrao` (regras R6 e R6-b do protocolo):**

1. Descubra o DNS que a rede entrega por DHCP na interface usada:

   | Sistema | Comando | O que procurar |
   | --- | --- | --- |
   | Windows | `netsh interface ipv4 show dnsservers` | "configured through DHCP" na interface ativa |
   | macOS | `ipconfig getpacket en0` | `domain_name_server` |
   | Linux | `nmcli dev show <interface>` ou `resolvectl status` | `IP4.DNS` |

2. Se for um endereço privado ou do provedor, ele é o `padrao`.
3. Se o DHCP entregar um resolvedor **público** (1.1.1.1, 8.8.8.8 e afins),
   como na `rede-c`, use o **gateway** da interface (Windows:
   `Get-NetRoute -DestinationPrefix 0.0.0.0/0`), desde que ele responda na porta
   53. Foi o que o lote analisado fez, com o `192.168.1.1`.
4. Nunca use detecção automática nem um DNS configurado à mão no sistema.

### 4.2 Ficha da rede

```bash
python Sprint01/coleta/validar_rede.py --rede-id rede-X \
    --padrao padrao=<ip> --saida Sprint02/dados/rede-X_ficha_AAAAMMDD.json
```

| Classificação | Significa | Consequência |
| --- | --- | --- |
| (a) | o padrão é um resolvedor independente | experimento completo |
| (b) | o padrão encaminha a um público (caso da `rede-c`) | entra; "padrão × público" vira "encaminhador com cache × acesso direto" |
| (c) | a porta 53 é interceptada | só DoT e DoH fazem sentido |

### 4.3 Coleta

O lote analisado usou **60 rodadas a cada 10 s, 15 domínios de piloto, sem
zona**. Para repetir o desenho com o coletor atual:

```bash
python Sprint01/coleta/coletor.py --rede-id rede-X --rodadas 60 --intervalo 10 \
    --padrao padrao=<ip> --saida <pasta temporária>/rede-X.csv  2>> <pasta temporária>/rede-X.log
```

Sem `--dominios`, o coletor usa os mesmos 15 domínios de piloto. Sem `--zona`,
roda em modo B (só C3), como o lote. Sem `--semente`, ele sorteia uma e a
registra no log. A semente do lote (`911652765`) só repete a mesma ordem com o
coletor do commit `d1f24fb`, porque o sorteio atual é feito por bloco.

**Esta reprodução não é idêntica ao lote, e não deve ser.** O coletor atual
respeita no máximo 1 consulta por segundo a cada serviço público (R8), uma
regra de ética do enunciado que o lote violou (pico de 10 consultas no mesmo
segundo). Com a cadência, cada rodada leva cerca de 1 minuto, e as rodadas
deixam de sair a cada 10 s: o intervalo efetivo passa a ser o tempo da
rodada. A ordem também é sorteada por bloco, e o DoH grava versão HTTP e
handshakes. Quem precisar do instrumento exato do lote pode recuperar o
coletor do commit `d1f24fb`:

```bash
git show d1f24fb:Lab5/Sprint01/coleta/coletor.py > /tmp/coletor_d1f24fb.py
```

Mas **não** deve reduzir a cadência para reproduzir o pico de consultas. É
melhor aceitar a diferença e declará-la.

## 5. Nível C — coletar pelo protocolo completo (7 dias)

O desenho completo nunca foi executado (D14), mas tudo está pronto: lista de
180 domínios, cadência, ordem por bloco e script de coleta. No Windows,
a partir de `Lab5/`:

```powershell
# passos 1 a 3: ambiente, ficha e rodada de teste (0 falhas e TLS 1.3)
.venv\Scripts\python.exe Sprint01\coleta\ambiente.py
.venv\Scripts\python.exe Sprint01\coleta\validar_rede.py --rede-id rede-X `
    --padrao padrao=<ip> --saida Sprint02\dados\rede-X_ficha_AAAAMMDD.json
.venv\Scripts\python.exe Sprint01\coleta\coletor.py --rede-id rede-X --rodadas 1 `
    --padrao padrao=<ip> --dominios Sprint02\dominios\c3.txt --saida $env:TEMP\teste.csv

# passo 4: 336 rodadas a cada 30 min, log e ficha diária
powershell -ExecutionPolicy Bypass -File Sprint02\coletar_rede.ps1 `
    -RedeId rede-X -Padrao <ip> -Dominios Sprint02\dominios\c3.txt
```

No macOS e no Linux, chame o coletor diretamente com `--rodadas 336
--intervalo 1800 --dominios Sprint02/dominios/c3.txt` e redirecione a saída de
erros para `Sprint02/dados/rede-X.log`. Para retomar depois de uma queda, use
o mesmo `--saida` e só as rodadas que faltam (Protocolo, 6.7). Depois da
coleta, rode `consolidar_base.py`, `validar_base.py` e a análise por rede
(Protocolo, 12.3).

Com uma zona DNS própria (D1), acrescente `--zona <zona> --nomes-c1 10
--nomes-c2 10` para ter C1 e C2 e responder à Q2.

## 6. Como acessar e interpretar os dados

### 6.1 Ler a base

```python
import csv, gzip
with gzip.open("Sprint02/base_validada/consultas.csv.gz", "rt", encoding="utf-8") as f:
    linhas = [r for r in csv.DictReader(f) if r["lote"] == "provisoria"]
```

Todos os campos são texto, iguais ao bruto. Converta `latencia_ms` com
`float`. Uma latência vazia indica uma falha, e nesse caso `rcode` ou `erro`
dizem qual foi.

### 6.2 Colunas principais

| Coluna | Significado |
| --- | --- |
| `lote` | `piloto`, `provisoria` (a base da S02) ou `definitiva` (vazio) |
| `rede_id` | identificador opaco da rede (`rede-c`) |
| `rodada_id` | carimbo UTC do início da rodada; junto com `nome`, forma o **bloco** |
| `ordem` | posição sorteada da consulta na rodada |
| `experimento` | `E-1` (resolvedores em Do53) ou `E-2` (protocolos) |
| `resolvedor` | `1.1.1.1`, `8.8.8.8` ou `padrao` |
| `protocolo`, `conexao` | `Do53`/`DoT`/`DoH`; `unica`/`nova`/`reaproveitada` |
| `condicao_cache` | `C3` em todo o lote |
| `nome` | domínio consultado |
| `latencia_ms` | M1, em ms |
| `t_tcp_ms`, `t_tls_ms` | handshakes, só no DoT com conexão nova (no lote) |
| `rcode`, `erro` | resultado da consulta (M8) |
| `ttl` | TTL devolvido |
| `s_desde_ultima_consulta` | segundos desde a última consulta do mesmo resolvedor ao mesmo nome (usado na sensibilidade S1) |
| `pop_id` | instância anycast do 1.1.1.1 (`id.server`), por rodada |
| `rtt_ms` | M11, RTT TCP por rodada (porta 443 nos públicos, 53 no padrão; não comparar entre os dois tipos) |
| `reconectou` | M12: se a conexão "reaproveitada" precisou reabrir |
| `versao_*` | pilha do cliente |
| `arquivo_origem`, `linha_origem` | volta à linha do CSV bruto |
| `sinalizacoes` | só na base validada: por exemplo, latência discrepante (mantida) |

O dicionário completo, com as 34 colunas e os tipos, está em
[`Sprint02/base/README.md`](../Sprint02/base/README.md).

### 6.3 Regras de interpretação

1. **Nunca misture lotes.** Filtre `lote == "provisoria"`.
2. **Compare dentro do bloco.** O Δ é calculado entre tratamentos da mesma
   rodada e do mesmo nome, nunca entre rodadas.
3. **A unidade de inferência é o nome** (E-1), não a consulta. As 20
   consultas de um nome não são independentes.
4. **O `padrao` é o roteador**, que guarda cache e encaminha aos públicos.
   Ele não é um terceiro resolvedor.
5. **O `rtt_ms` do padrão não mede distância.** O `connect` TCP na porta 53 do
   roteador demora mais que a própria resposta UDP.
6. **As discrepantes são reais.** São recursões de 100 a 300 ms, e não erros.
   Elas são sinalizadas, não removidas (sensibilidade S6).
7. **No E-2 há um nome só** (`google.com`). O custo do protocolo vale para esse
   nome e esse cliente.

## 7. Limitações para a reprodução

| Limitação | Efeito | O que fazer |
| --- | --- | --- |
| A internet não se repete | a mesma rede em outro dia dá outros valores: rotas, carga e instâncias anycast mudam | comparar **direção** e ordem de grandeza, não valores |
| A rede não é identificada | provedor, cidade e IP público não são publicados (privacidade) | reproduzir em rede própria e registrar a ficha |
| O padrão depende da rede | em outra rede o padrão pode ser o resolvedor do provedor, classe (a), e a comparação muda de sentido | ler a classificação da ficha antes de comparar |
| O coletor atual não é o do lote | cadência, ordem por bloco e registro do DoH mudaram depois (R8, V5) | ver 4.3; recuperar `d1f24fb` só para estudar o instrumento |
| A cadência ética impede rodadas a cada 10 s | o intervalo efetivo fica em ≈ 1 min | aceitar e declarar a diferença |
| `interface` vazia no Windows | o CSV não diz se foi cabo ou Wi-Fi (V6) | registrar no log ou no README do lote |
| Dependência da Team Cymru | sem acesso ao serviço, a ficha não identifica o AS dos upstreams | rodar a ficha de novo depois; o AS indeterminado não acusa interceptação desde `e725bd4` |
| Sem zona DNS do grupo | C1 e C2 não se reproduzem, e a Q2 fica sem dado | registrar uma zona sem DNSSEC, fora de Cloudflare e Google (D1) |
| Python do macOS | LibreSSL negocia TLS 1.2 e encarece o DoT | usar Python com OpenSSL (Homebrew, pyenv, python.org) |
| Semente | repete a **ordem** das consultas, não as latências | — |
