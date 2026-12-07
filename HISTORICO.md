# Histórico da Mosca Knight

Uma mosca-das-frutas (*Drosophila*) aprendendo a jogar Hollow Knight. O corpo é
o NeuroMechFly (FlyGym), o cérebro pode ser a fiação real do conectoma FlyWire,
e ela joga só vendo a tela e apertando teclas.

Quase tudo aconteceu em dois dias, 13 e 14/10/2026, e continuou em 16, 18, 19,
20, 21, 22, 24, 25 e 28/10 e em 15/11, com uma revisão em 06/12: 121 commits,
138 treinos e 3.054 partidas da mosca (~38 h de jogo) registradas no Supabase.

Os horários vêm dos commits do git (a partir de 13/10 18:27) e dos treinos
registrados no Supabase. O que veio antes do primeiro commit está marcado como
**"antes das 18:27"**. A revisão de 06/12 foi feita no notebook, sem o jogo: os
números por chefe mais recentes aqui são de 21/10 (os do PC do jogo não foram
lidos), e de 22/10 a 15/11 só há o que o Supabase guarda (seção 17).

## Onde estamos (06/12, 21:55)

- **Novidades de 06/12 (seção 16), ainda não testadas no jogo:**
  - nas arenas, as teclas saem **sorteadas pela vontade do cérebro**, em vez do
    limiar fixo, para ela variar e o treino aprender com a variação;
  - o **retorno esperado** (a base da vantagem) ganha uma versão que sabe a vida,
    a alma e quanto do chefe já saiu; cada treino usa a que errar menos;
  - o **especialista** é validado só pelas suas lutas e não precisa mais imitar
    melhor que a base: as 10 lutas de avaliação decidem.
- **A revisão de 06/12 (seção 15):** o olho e a fiação central são da mosca de
  verdade; o jeito de aprender não é. Ela aprende imitando você, por
  retropropagação, em lotes entre as sessões.
- **Melhor resultado contra chefe:** o especialista da Gruz Mother (#80) chegou a
  vencer 7 de 10 lutas (21/10). Soul Warrior: 2 de 10 (#77).
- **Campeã geral:** #130 (rede inventada, com memória), treinada em 28/10: venceu
  a #123 por −2,1 × −2,6 por minuto (+21%), provavelmente fora das lutas (seção
  17). Antes dela, #109, #113 (conectoma) e #123.
- **Treino de 06/12 no notebook:** a #138, só com as gravações até 14/10 (as que
  estão no notebook e na release do GitHub), partindo da #47. Foi marcada como
  **descartada** no Supabase, para não disputar com a #130 (seção 17).
- **`notebook.py trazer` consertado (06/12 21:55):** de 21/10 a 06/12, ele não
  achava nenhum treino geral novo e sempre respondia "Nada novo". Agora pega a
  #137 (15/11), a mais recente que nunca disputou (seção 17).
- **Currículo de chefes:** um chefe de cada vez. Desde 21/10 22:03, ela domina um
  chefe com **10 vitórias dela, sem a sua ajuda, no Sintonizado**, e o cérebro que
  venceu fica guardado. Desde 14:54, ela não pula o chefe nem revisa os já
  dominados; a cada 30 min empacada, o painel pede lutas suas contra ele.
- **Especialistas por chefe:** cada arena tem um cérebro próprio. Desde 21/10
  21:38, o candidato reveza as lutas com o atual e sai assim que não puder mais
  alcançá-lo. Desde 23:29, as suas lutas pesam 2× no treino dele e as dela 0,5×.
- **Reflexos nas lutas:** para na beira dos espinhos, não esquiva contra a parede
  (21/10 23:00) e, com o reflexo de mira (23:29), não golpeia nem solta magia sem
  o inimigo onde pegam: com ele atrás, ela vira. Estes dois usam a posição do
  Cavaleiro e do inimigo, que vem do plugin, não da tela (seção 15).
- **Registro:** em 06/12, por volta das 20:40, o Supabase respondeu erro 526; às
  21:29 já respondia de novo (a #138 foi registrada).
- **Panteões:** desde 21/10 03:10 recomeçam sozinhos depois de cada tentativa, e o
  painel avisa quando todos os chefes de um panteão estiverem dominados.
- **Onde ela treina:** nas estátuas do **Salão dos Deuses**, no automático:
  desde 20/10 16:06, ao fim de cada luta, perdendo ou vencendo, o plugin a
  leva de volta à mesma luta e no mesmo nível (55 voltas seguidas sem falha,
  das 16:10 às 23:00). Nesse período: ~18 golpes, ~9 danos e ~0,7 derrota por
  minuto, e nenhum loop.
- **Juiz:** desde 14/10 03:16, um plugin dentro do jogo conta exatamente o que
  aconteceu (dano, cura, morte, geo, golpes, inimigos mortos, sala, posição,
  dano no chefe, sombra). Desde 20/10 15:05, perder no Salão dos Deuses também
  conta como morte. A leitura pela tela fica de reserva.
- **Teclas:** a mosca aperta as ações por dentro do jogo (plugin), então joga
  com o foco em qualquer janela. **Esc** (ou Start no controle) a tira do jogo.
- **Reflexos:** além dos de sair do lugar, presa e loop, desde 20/10 14:44 ela
  para na beira dos espinhos onde já caiu (memória das bordas).
- **Ajuda pelo controle:** você grava e corrige pelo controle; a mosca aprende
  as ações e continua jogando pelo plugin. Ligue o controle **depois** de abrir
  o jogo: no Proton, um controle já conectado não é visto.
- **Onde treinar:** no PC do jogo (automático, depois de cada gravação) ou em
  outro computador (`notebook.py enviar`, `./notebook.sh`, `notebook.py trazer`).
- **Dados:** 270 gravações suas (241 delas correções ao vivo).

---

## Em uso de quando até quando

Cada solução que foi trocada por outra melhor, com o período em que esteve em uso.

| Função | Solução | Em uso | Substituída por |
|---|---|---|---|
| Ler o que aconteceu no jogo | Leitura do HUD pela tela (máscaras, alma, geo) | antes das 18:27 → 14/10 03:16 | Plugin de dentro do jogo (fica como reserva) |
| Olho da mosca | Versão 1: periferia 18×32 (brilho + movimento) | antes das 18:27 → 13/10 18:56 | Versão 2: periferia + fóvea + memória de ~0,15 s |
| Olho da mosca | Versão 2: memória de ~0,15 s | 13/10 18:56 → 14/10 03:59 | Versão 3: + memória dos últimos segundos (~1 s e ~4 s) |
| Aprender com as gravações | Imitação pura | 13/10 17:59 (treino #1) → 18:37 | Imitação pesada pela recompensa |
| Pesar o que deu certo | Peso pela recompensa | 13/10 18:37 → 21:45 | Peso pela vantagem (AWR, ~3 s de horizonte) |
| Cérebro | Só a rede inventada (mlp) | 13/10 17:59 → 21:16 | mlp e conectoma revezando no torneio |
| Ponto de partida do treino | Cada versão treinada do zero | 13/10 17:59 → 14/10 04:08 | Parte da melhor versão do mesmo cérebro |
| Criar desafiante | Todo treino criava uma | 13/10 19:39 → 14/10 04:08 | Só se aprendeu algo (validação melhor que o ponto de partida) |
| Experiência própria no treino | ~33 min das partidas recentes da mosca | 13/10 19:39 → 14/10 03:53 | ~1,5 h |
| Trocar a versão que joga | Treinou, já joga | 13/10 17:59 → 19:39 | Torneio campeã × desafiante |
| Veredito do torneio | Margem fixa | 13/10 19:39 → 20:04 | Margem + 2× incerteza para vencer |
| Regra para perder | Atrás 0,5/min já perde | 13/10 20:04 → 14/10 02:02 | Só perde cedo se atrás com segurança (simétrica) |
| Morte | Não detectada (renascer virava cura) | antes das 18:27 → 13/10 20:04 | Morte pelo HUD |
| Sala nova | Fotos da entrada da sala | 13/10 21:30 → 14/10 03:16 | Nome real da sala, pelo plugin |
| Saber onde ela está | Hábito de abrir o mapa (Tab) a cada 45 s + marca da Bússola | 13/10 21:30 / 22:50 → 14/10 03:25 | Posição exata pelo plugin |
| Presa na parede | Deslizamento da câmera | 13/10 21:38 → 14/10 03:34 | Posição real (plugin) |
| Andando em círculos | Câmera indo e voltando | 13/10 22:55 → 14/10 03:34 | Posição real (plugin) |
| Parada | Movimento médio da imagem | antes das 18:27 → 14/10 03:34 | Velocidade real (plugin) |
| Golpe acertado | Alma subindo de repente | antes das 18:27 → 14/10 03:16 | Cada golpe, pelo plugin (de ~1,5 para ~13 por minuto) |
| Treinar depois de gravar | Esperava a disputa acabar | 13/10 22:50 → 14/10 00:52 | Treina na hora, interrompendo a disputa |
| Ligar e desligar | Botões do painel | antes das 18:27 → 14/10 01:00 | Atalhos Ctrl+Alt+G / Ctrl+Alt+C (os botões continuam) |
| Saber o que você aperta | Teclado do sistema (só teclado) | antes das 18:27 → 14/10 12:34 | Ações lidas do jogo pelo plugin (teclado ou controle); sem plugin, teclado |
| Ação "Mapa" (Tab) | A mosca podia abrir o mapa | 13/10 21:30 → 14/10 13:08 | Removida (ela não usava o que via; a exploração vem do plugin) |
| Dados por treino | Cada quadro uma vez | 13/10 17:59 → 14/10 13:26 | Metade espelhada (Esquerda ↔ Direita): quase o dobro de dados |
| Quadros julgados pela tela | Mesmo peso que os do plugin | antes das 18:27 → 14/10 13:26 | Metade do peso |
| Tecla K | Só "Foco" (sempre segurada 1,5 s) | antes das 18:27 → 14/10 13:54 | "Foco" (segurado) e "Magia" (toque) |
| Reflexo de presa | Meia-volta | 13/10 21:38 → 14/10 13:57 | Primeiro tenta escalar; se continuar presa, meia-volta |
| Correções durante uma disputa | Sempre interrompiam a disputa | 14/10 00:52 → 13:57 | Não interrompem se a desafiante estiver na frente |
| Segurar o pulo | Sem limite | antes das 18:27 → 14/10 14:08 | No máximo 0,6 s; querendo mais, solta e aperta de novo |
| Escolher o ponto de partida | A campeã, se do mesmo cérebro | 14/10 04:08 → 18:22 | A melhor na validação entre campeã, desafiante e as 3 mais recentes |
| Fim da disputa | Aos 15 min sem vencer, perde | 13/10 19:39 → 14/10 18:22 | Na frente sem certeza: até 30 min; rodadas vazias não contam |
| Chefe vencido | Igual a um inimigo comum (+1) | 14/10 03:16 → 18:30 | +5 (Salão dos Deuses ou 200+ de vida) |
| Peso das teclas raras no treino | Até 3× para todas | 13/10 19:57 → 14/10 20:13 | Até 15× para habilidades (magia, super investida, ferrão) |
| Gravações | Recompensa já somada por quadro | antes das 18:27 → 14/10 02:21 | Marcas de evento (02:21) → contagem de cada evento + pesos + estado do jogo (03:31) |
| Apertar as teclas da mosca | XTest, só com o jogo em foco | antes das 18:27 → 14/10 23:40 | Por dentro do jogo, pelo plugin (XTest de reserva) |
| Inimigo morto | +1 sempre, mesmo renascido | 14/10 03:16 → 23:40 | +1 na primeira vez; +0,1 para o mesmo inimigo renascido |
| Ferir o chefe | Só os +5 de vencê-lo, no fim | 14/10 18:30 → 23:40 | +0,03 a cada 1% da vida dele, além dos +5 |
| Resolução do jogo | 1920×1080 (área real ~1912×1046 por causa da barra do Wine) | antes das 18:27 → 14/10 ~23:15 | 1280×720 em janela |
| Parar a mosca | Ctrl+Alt+C ou o botão do painel | antes das 18:27 → 19/10 16:22 | Também Esc (teclado) ou Start (controle) |
| Loop e presa | −0,6 cada | 13/10 23:28 → 20/10 14:20 | Loop −1,2, presa −1,5, mais "forçando a parede" (−0,5) e "nada de novo há 1 min" (−0,5) |
| Espinhos e ácido | −1 a mais no dano | 14/10 14:15 → 20/10 14:44 | −2 a mais, e o reflexo de parar na borda conhecida |
| Loop nas arenas do Salão | Punido como em qualquer sala | 13/10 22:55 → 20/10 14:44 | Não conta (lá ir e voltar é lutar) |
| Perder no Salão dos Deuses | Não contava (o Cavaleiro acorda do sonho, não morre) | 14/10 19:35 → 20/10 15:05 | Morte (−8), pela luta não terminada |
| Voltar para a luta | Você a colocava de novo na estátua | 14/10 19:35 → 20/10 14:44 | Plugin: abre o desafio e entra no mesmo nível (só derrota até 15:14; depois também vitória; confiável desde 16:06) |
| Qual chefe enfrentar | Sempre a mesma estátua | 20/10 14:44 → 21/10 01:08 | Currículo: avança por domínio (7 de 10), revisa os dominados, avisa quando empaca |
| Peso da Magia e do Foco no treino | Magia até 15×, Foco até 3× | 14/10 20:13 → 21/10 01:02 | Magia até 5×, Foco até 6× |
| Cura com 1-2 máscaras | +0,3 a mais | 14/10 14:15 → 21/10 01:02 | +1,0 a mais; magia no vazio e magia em vez de curar: −0,5 cada |
| Revezar os cérebros no treino | Uma vez cada (mlp, conectoma, mlp...) | 13/10 21:16 → 21/10 01:08 | A outra arquitetura a cada 3 treinos |
| Cérebro nas arenas | O mesmo cérebro geral para todos os chefes | 14/10 19:35 → 21/10 01:30 | Um especialista por arena (avaliado por vitórias em 10 lutas) |
| Resultado das lutas de chefe | Só as iniciadas numa estátua | 20/10 14:44 → 21/10 01:43 | Toda luta de chefe, de estátua ou de panteão, pela sala |
| Recomeçar um panteão | Você, a cada tentativa | 14/10 19:35 → 21/10 03:10 | Plugin: volta à porta e recomeça o mesmo panteão |
| Desenho do cérebro | Amostra de ~17 mil neurônios, como no FlyWire | 13/10 → 21/10 00:44 | Silhueta dos 139 mil e posições mais simétricas (só a ilustração) |
| Sair da sala das estátuas | Livre | antes das 18:27 → 21/10 04:08 | Vetado perto das saídas (botão "Só no salão" desde 04:11) |
| Pular e revisar chefes no currículo | Pula depois de 60 min sem domínio; revisa um dominado a cada 4 lutas | 21/10 01:08 → 14:54 | Desligados: só troca quando dominar ou quando você escolher outra estátua |
| Começar um treino | Na hora | 13/10 17:59 → 21/10 16:46 | Só com memória livre (4,5 GB o geral, 3 GB o de especialista) |
| Avaliar um especialista | O candidato jogava as 10 lutas sozinho | 21/10 01:30 → 21:38 | Reveza com o atual e sai assim que não pode mais alcançá-lo |
| Domínio de um chefe | 7 das últimas 10 | 21/10 01:08 → 22:03 | 10 vitórias dela, sem a sua ajuda, no Sintonizado |
| Esquiva contra a parede | Livre | antes das 18:27 → 21/10 23:00 | Vetada perto de uma parede já batida; esquiva (−0,1) e golpe (−0,05) na parede punidos |
| Golpe e magia sem alvo | Livres | antes das 18:27 → 21/10 23:29 | Reflexo de mira: vetados com o inimigo fora do alcance; com ele atrás, ela vira |
| Peso das lutas no especialista | Como no treino geral | 21/10 01:30 → 23:29 | As suas 2×, as dela 0,5× |
| Apertar as teclas | Limiar fixo (aperta acima de 0,5, solta abaixo de 0,35) | antes das 18:27 → 06/12 | Nas arenas, sorteadas pela vontade (temperatura 0,5, um sorteio a cada 0,2 s) |
| Retorno esperado (base da vantagem) | Estimador linear só com a periferia do olho | 13/10 21:45 → 06/12 | Dois estimadores, só a tela e tela + estado do jogo; cada treino usa o que errar menos |
| Validação do especialista | Todos os quadros da arena (a maioria dela) | 21/10 01:30 → 06/12 | Só as suas lutas na arena (com pelo menos ~10 s delas) |
| Filtro "aprendeu algo" no especialista | Precisava imitar melhor que a base | 21/10 01:30 → 06/12 | Sem filtro: sempre vira candidato, e as 10 lutas decidem |
| Achar a desafiante do notebook (`notebook.py trazer`) | Filtro `config->especialista=is.null`, que barrava todo treino novo | 21/10 01:30 → 06/12 21:55 | `config->>especialista=is.null` (o campo vazio conta como nulo) |

---

## 1. Os primeiros passos (13/10, antes das 18:27)

O projeto começou com uma pergunta: dá para treinar a mesma mosca em vários
jogos, começando pelo Hollow Knight? Antes do primeiro commit já existiam:

- **O painel** (PyQt6 + pyqtgraph). A ideia inicial eram três janelas (jogo,
  mosca 3D, neurônios); ficou um painel no estilo de uma imagem de referência:
  **01 Pintar o cérebro** (neurônios que dá para estimular com um pincel) e
  **02 Veja a resposta** (a mosca 3D). A janela "Jogo" saiu: o painel só captura
  a janela da Steam.
- **A mosca 3D na frente do PC** (FlyGym/MuJoCo, renderizada fora da tela por
  EGL), apertando as teclas com as patas, com o jogo de verdade no monitor.
- **Captura e teclas.** A imagem do jogo vem da janela pelo X11 (python-xlib);
  as teclas são simuladas por **XTEST**, como um teclado físico, só com o
  Hollow Knight em foco: nunca digita em outro programa.
- **Todas as ações do jogo** nas suas teclas: A/D/W/S, Space, H (ataque),
  J (esquiva), K (foco), L (super investida), N (ferrão dos sonhos),
  M (magia rápida), Tab (mapa).
- **Gravar para ensinar:** você joga, o painel grava a tela (em cinza, para
  ocupar menos) e as suas teclas.
- **Estímulos pelo HUD**, lidos pela tela: dano é ruim; acertar e pegar geo é
  bom; ficar parada é ruim.
- **Supabase** (projeto "Mosca Knight"): treinos, sessões e partidas registrados
  por REST, com a chave só no `.env`. Repositório privado no GitHub.

**Treinos #1 (17:59), #2 (18:12) e #3 (18:23):** imitação pura das suas
gravações, de 24 mil a 47 mil quadros.

## 2. A mosca aprende de verdade (13/10, 18:27–23:13)

| Data e hora | O que entrou | Ferramenta ou lógica |
|---|---|---|
| 13/10 18:27 | Primeiro commit: painel, mosca 3D, imitação, Supabase | `jogar.py`, `treinar.py`, `registro.py` |
| 13/10 18:37 | **Fase 2:** imitação pesada pela recompensa | o que veio antes de um prêmio pesa mais |
| 13/10 18:39 | Jogar uma versão antiga: `jogar.py --treino N` | modelo baixado do Supabase |
| 13/10 18:42 | Comparar versões pelas partidas | `comparar.py` |
| 13/10 18:56 | **Fase 3:** olho versão 2 | periferia + fóvea + tela de 5 quadros antes |
| 13/10 19:12 | Reflexo de sair do lugar | parada demais: tenta andar ou pular |
| 13/10 19:39 | **Fase 4:** aprende jogando, **torneio campeã × desafiante** | rodadas alternadas de 1 min |
| 13/10 19:57 | Ataque em toques repetidos, Foco segurado 1,5 s | ela não conseguia atacar nem curar |
| 13/10 20:04 | Morte pelo HUD, torneio estatístico, testes automáticos | vence só com margem > 2× a incerteza |
| 13/10 20:08 | "De X para Y houve W% de melhoria" | `comparar.py X Y` |
| 13/10 20:21 | Código em módulos (`mosca/`) e conectoma preparado | `preparar_conectoma.py` (dados FlyWire 783) |
| 13/10 21:16 | **Fase 5:** cérebro com a **fiação real da mosca** | `RedeConectoma`: visual → central → descendente |
| 13/10 21:17 | Zonas de comando: 10 grupos descendentes reais por tecla | neurônios que levam o comando ao corpo |
| 13/10 21:30 | Exploração: Tab, hábito do mapa, prêmio por sala nova | foto da entrada da sala |
| 13/10 21:38 | Detector de **presa** | deslizamento da câmera (correlação de fase) |
| 13/10 21:45 | Peso pela **vantagem (AWR)**, cache do olho | estimador de valor, horizonte de ~3 s |
| 13/10 21:51 | Protótipos antigos removidos | `painel.py`, `mosca3d.py` |
| 13/10 22:37 | **Modo diagnóstico** | foto antes/depois de cada evento em `diagnostico/` |
| 13/10 22:41 | HUD escurecido não vira mais morte | mapa aberto, transição, menu |
| 13/10 22:42 | Treino ignora as mortes falsas antigas | uma sessão tinha 29 |
| 13/10 22:50 | Mapa pela **Bússola Errante**; revezamento mlp/conectoma; treino espera a disputa | marca achada por correlação |
| 13/10 22:55 | Detector de **loop** (andando em círculos) | câmera indo e voltando sem nada de bom |
| 13/10 23:02 | Painel de **evolução** | `evolucao.py` |
| 13/10 23:07 | Partidas registram presas, loops e lugares no mapa | colunas novas no Supabase |
| 13/10 23:11 | Abre tudo com um clique ou **Ctrl+Alt+M** | `iniciar_mosca.sh` + atalho do GNOME |
| 13/10 23:13 | Sala nova não dá mais para burlar | ela estava viciada em entrar e sair |

**Por que o torneio (19:39):** ele nasceu de uma regra sua, *"se tem chance de
piora, não faça"*. Todo treino gera uma **desafiante**, e a **campeã** só é
trocada se a desafiante jogar comprovadamente melhor. Assim a mosca aprende
sozinha sem nunca piorar quem está jogando.

**Os dois cérebros (desde 21:16):** a rede inventada ("mlp") e o conectoma, em
que neurônios e ligações são os da mosca real e só a força de cada grupo é
aprendida. O primeiro conectoma foi o treino #12, às 21:15.

## 3. As disputas (13/10 22:32 → 21/10 03:04)

| Versão | Treinada em | Cérebro | Resultado | Recompensa/min (desafiante × campeã) |
|---|---|---|---|---|
| #14 | 13/10 22:32 | mlp | interrompida em 23:28 (pesos mudaram) | −0,8 × −5,6 (contra #6) |
| **#15** | 13/10 23:31 | **conectoma** | **🏆 venceu a #6** | −1,4 × −4,3 (**+67%**) |
| #16 | 13/10 23:49 | mlp | perdeu | −2,6 × −2,0 |
| #17 | 14/10 00:22 | conectoma | interrompida (gravação nova) | −3,2 × −0,2 |
| #18 | 14/10 00:54 | mlp | perdeu | −4,4 × −1,7 |
| #19 | 14/10 01:27 | conectoma | interrompida | −3,8 × −2,2 |
| #20 | 14/10 01:41 | mlp | perdeu | −3,5 × −2,8 |
| **#21** | 14/10 01:52 | **conectoma** | **🏆 venceu a #15** | −2,6 × −4,0 (**+34%**) |
| #22 | 14/10 02:48 | conectoma | não disputou (vida lida errada) | — |
| #23 | 14/10 02:53 | conectoma | perdeu para a #21 | −13,2 × −5,4 |
| #24 | 14/10 03:42 | mlp | perdeu para a #21 | −15,1 × −4,9 |
| #25 | 14/10 04:02 | conectoma, **com memória**, do zero | interrompida (correção ao vivo; o painel caiu antes de registrar o placar) | — |
| #26 | 14/10 04:17 | conectoma, **com memória**, **partindo da #21** | interrompida, ganhando (correção ao vivo) | −5,3 × −7,9 |
| #27 | 14/10 13:06 | mlp, com memória | interrompida, ganhando | −5,7 × −7,2 |
| #28 | 14/10 13:17 | conectoma, com memória | interrompida | −4,4 × −3,6 |
| **#29** | 14/10 13:20 | **mlp, com memória**, partindo da #27 | **🏆 venceu a #21** (a primeira campeã com memória) | −4,6 × −13,3 (**+65%**) |
| #30 | 14/10 13:36 | conectoma | empate até 15 min → perdeu | −8,1 × −6,8 |
| #31 | 14/10 14:19 | mlp | na frente, sem certeza, aos 15 min → perdeu | −5,8 × −7,6 |
| #32 | 14/10 15:08 | conectoma | empate → perdeu | −7,5 × −7,0 |
| #33 | 14/10 15:42 | mlp | empate → perdeu (7 rodadas vazias) | −4,3 × −3,9 |
| #34 | 14/10 16:16 | conectoma | na frente, sem certeza → perdeu | −6,6 × −8,3 |
| **#35** | 14/10 16:52 | **mlp**, partindo da #29 | **🏆 venceu a #29** | −3,0 × −5,0 (**+39%**) |
| #36 | 14/10 17:09 | conectoma | perdeu | −9,2 × −5,6 |
| #37 | 14/10 17:19 | mlp | empate → perdeu | −7,4 × −7,2 |
| #38 | 14/10 17:54 | conectoma | empate → perdeu | −4,4 × −4,2 |
| #39 | 14/10 18:38 | mlp | empate → perdeu | −7,2 × −7,3 |
| **#40** | 14/10 19:47 | **conectoma**, partindo da #38 | **🏆 venceu a #35** (no Salão dos Deuses) | −7,1 × −18,7 (**+62%**) |
| #41 | 14/10 20:12 | mlp | substituída por um treino seguinte antes de disputar | — |
| #42 | 14/10 20:21 | conectoma | interrompida no começo | — |
| #43 | 14/10 20:25 | mlp | na frente sem certeza por 30 min → perdeu | −6,8 × −8,0 |
| #44 | 14/10 21:54 | conectoma | perdeu | −8,6 × −6,9 |
| **#45** | 14/10 22:50 | **mlp** | **🏆 venceu a #40** | −4,6 × −13,4 (**+66%**) |
| **#46** | 14/10 23:10 | **conectoma** | **🏆 venceu a #45** | −3,7 × −7,4 (**+50%**) |
| #47 | 16/10 14:04 | mlp | não disputou | — |
| **#48** | 18/10 05:21 | **mlp** | **🏆 venceu a #46** | −6,1 × −12,0 (**+49%**) |
| #49 | 19/10 15:27 | conectoma | perdeu | −16,3 × −8,5 |
| **#50** | 19/10 15:43 | **mlp** | **🏆 venceu a #48** | −2,9 × −5,8 (**+51%**) |
| #51 | 20/10 00:12 | conectoma | perdeu | −14,8 × −6,8 |
| **#52** | 20/10 00:24 | mlp | 🏆 venceu a #50 (na sala sem saída, ver seção 10) | −1,6 × −3,7 |
| #53 a #55 | 20/10 00:40–01:09 | conectoma e mlp | perderam para a #52 | — |
| **#56** | 20/10 01:41 | mlp | 🏆 venceu a #52 (na sala sem saída) | −4,3 × −7,1 |
| #57 a #63 | 20/10 01:55–06:07 | conectoma e mlp | perderam para a #56 | — |
| **#64** | 20/10 06:18 | mlp | 🏆 venceu a #56 (na sala sem saída) | −9,0 × −10,6 |
| #65 | 20/10 07:43 | conectoma | perdeu | −13,2 × −8,0 |
| #66 | 20/10 07:54 | mlp | interrompida | — |
| #67 | 20/10 14:21 | conectoma | perdeu (empate, no Salão dos Deuses) | −22,1 × −22,6 |
| **#68** | 20/10 15:26 | **mlp** | **🏆 venceu a #64** (no Salão dos Deuses) | −9,7 × −16,3 (**+41%**) |
| #69 | 20/10 16:24 | conectoma | perdeu | −12,0 × −14,6 |
| #70 | 20/10 23:30 | mlp | perdeu | −16,6 × −13,9 |
| #71 | 21/10 00:13 | conectoma | perdeu | −15,9 × −15,2 |
| #72 | 21/10 00:53 | mlp | interrompida | −28,2 × −25,8 |
| #73 | 21/10 01:14 | mlp | perdeu | −36,2 × −28,5 |
| #74 | 21/10 01:28 | mlp | perdeu | −19,5 × −20,0 |
| #75 | 21/10 02:11 | mlp | especialista da Gruz Mother: descartado | — |
| #76 | 21/10 02:32 | conectoma | em disputa | — |
| #77 | 21/10 02:53 | mlp | especialista do Soul Warrior: assumiu (2 × 0 vitórias em 10) | — |
| #78 | 21/10 03:04 | mlp | especialista do Failed Champion: assumiu (sem referência da geral) | — |

A #15 foi a **primeira vitória do cérebro real**, e a #21 o venceu de novo. Depois
vieram duas campeãs mlp com memória (#29 e #35), de novo o cérebro real (#40 e
#46) e, desde 18/10, só a mlp (#48, #50, #52, #56, #64, #68). As vitórias de
#52, #56 e #64 aconteceram numa sala sem inimigos e valem pouco (seção 10).
Entre as vitórias, muitos **empates**: por isso, às 18:22, o torneio passou a dar
mais tempo a quem está na frente e o treino passou a aproveitar quem empatou.

**Depois da #78** (do Supabase, lido em 06/12; só as versões gerais, os
especialistas estão na seção 17):

| Versão | Treinada em | Cérebro | Resultado | Recompensa/min (desafiante × campeã) |
|---|---|---|---|---|
| #81, #82 | 21/10 03:57–04:00 | mlp | interrompida e substituída | — |
| #83 | 21/10 04:09 | conectoma | perdeu para a #68 | −34,7 × −31,6 |
| #91 | 21/10 05:34 | mlp | perdeu (empate até o fim) | −27,1 × −27,4 |
| #100 a #102 | 21/10 07:11–08:08 | mlp e conectoma | perderam para a #68 | — |
| #103 | 21/10 14:42 | mlp | interrompida | — |
| #105 | 21/10 14:56 | conectoma | perdeu | −19,6 × −7,4 |
| **#109** | 21/10 16:45 | **mlp** | **🏆 venceu a #68** | −5,4 × −10,3 (**+47%**) |
| #112 | 21/10 21:38 | mlp | interrompida | — |
| **#113** | 21/10 21:58 | **conectoma** | **🏆 venceu a #109** (o cérebro real volta, depois da #46) | −3,2 × −13,7 (**+77%**) |
| #119 | 22/10 00:02 | conectoma | interrompida | −47,5 × −28,6 |
| #122 | 22/10 16:11 | conectoma | substituída | — |
| **#123** | 22/10 16:14 | **mlp** | **🏆 venceu a #113** | −3,8 × −6,2 (**+39%**) |
| #128 | 28/10 11:37 | mlp | interrompida | −4,1 × −2,5 |
| **#130** | 28/10 12:15 | **mlp** | **🏆 venceu a #123** (provavelmente fora das lutas, seção 17) | −2,1 × −2,6 (**+21%**) |
| #135 | 28/10 14:06 | conectoma | perdeu para a #130 | −8,8 × −7,7 |
| #136 | 28/10 14:47 | mlp | interrompida | −9,8 × −9,2 |
| #137 | 15/11 09:56 | mlp | sem disputa (sem versão de partida registrada; código com mudanças não commitadas) | — |
| #138 | 06/12 21:29 | mlp | descartada (no notebook, só com dados até 14/10) | — |

## 4. Ajustes de comportamento (13/10 23:28 → 14/10 01:12)

| Data e hora | O que mudou | Por quê |
|---|---|---|
| 13/10 23:28 | Presa e loop −0,3 → −0,6; meia-volta com 4 s encostada | era o maior problema dela |
| 14/10 00:10 | Saem os botões Pausar e Reiniciar | sobras da fase de demonstração |
| 14/10 00:22 | Painel com 1 thread de contas; treino com metade dos núcleos, prioridade baixa | o jogo perdia FPS (12 threads girando à toa) |
| 14/10 00:28 | Tab segurado no máximo 3 s, depois descansa 10 s | ela abria o mapa e não soltava mais |
| 14/10 00:31 | Cérebro sem letras amontoadas; o mouse num botão mostra a zona | no conectoma as zonas ficam todas no centro |
| 14/10 00:52 | Parar a gravação treina na hora | antes esperava a disputa acabar |
| 14/10 01:00 | Atalhos **Ctrl+Alt+G** (gravar) e **Ctrl+Alt+C** (mosca joga) | sinais para o painel (`atalho_mosca.sh`) |
| 14/10 01:03 | Atalhos no rodapé do painel | para não precisar lembrar |
| 14/10 01:12 | Escalar parede não é presa | o save tem a Garra de Louva-a-deus |

## 5. Correção ao vivo e juiz mais justo (14/10, 02:02 → 02:57)

| Data e hora | O que mudou |
|---|---|
| 14/10 02:02 | **Correção ao vivo:** pegar o teclado quando ela erra. O trecho vira correção (peso 1,5), ela volta 2 s depois que você solta, a ajuda em apuros vira estímulo ruim, toque < 1 s é descartado. **Regra de perder simétrica.** |
| 14/10 02:21 | **Dano −2 e morte −8** (antes −1 e −3: ficar parada e andar em círculos puniam mais que morrer). Gravações passam a marcar dano e morte. |
| 14/10 02:25 | Mapa reconhece a área em qualquer tamanho de janela; o treino registra antes de pôr a desafiante no lugar. |
| 14/10 02:30 | Pontos verdes e vermelhos no cérebro só durante um estímulo de verdade. |
| 14/10 02:46 | Corrigido o erro que quebrava o fim do treino (desafiante sem número, treino de uma gravação sua sem terminar). |
| 14/10 02:49 | **Máscara tremendo** com 1 de vida não vira mais cura + dano falsos (~160 pares em 3 h de gravações; a #22 foi descartada por isso). |
| 14/10 02:57 | Geo: o "+N" sumindo e o geo zerado depois de morrer não contam mais. |

## 6. O juiz de dentro do jogo (14/10, 03:03 → 03:45)

Os erros da tela levaram à grande mudança do dia: em vez de adivinhar pela
imagem, perguntar ao próprio jogo.

| Data e hora | O que entrou | Ferramenta ou lógica |
|---|---|---|
| 14/10 03:03 | BepInEx 5.4.23.5 na pasta do jogo; .NET 8 para compilar | a Modding API só roda na versão antiga do jogo (1.5.78); o seu é a 1.5.12620 (Unity 6) |
| 14/10 03:11 | Plugin `mod/MoscaEventos`, compilado | Harmony: dano e morte de inimigos; estado 30×/s por UDP local |
| 14/10 03:13 | Primeiro teste: o BepInEx carregou e o plugin mandou dados | opção de inicialização na Steam |
| 14/10 03:16 | **Painel usa o juiz** quando o plugin está mandando | `mosca/juiz.py`; sem plugin, volta para a tela |
| 14/10 03:17 | Carregar o save não é sala nova | |
| 14/10 03:20 | Renascer no banco não é sala nova | |
| 14/10 03:25 | Com o plugin, a mosca não para mais para olhar o mapa | o mapa servia só ao painel |
| 14/10 03:31 | Gravações guardam a contagem de cada evento, os pesos e o **estado do jogo** | mudar um peso vale exato para gravações já feitas |
| 14/10 03:34 | **Parada, presa, loop e lugar novo pela posição real** | `DetectoresPelaPosicao` |
| 14/10 03:45 | Limpeza do que ficou sem uso | |

**A mosca continua vendo só a tela.** O plugin só substitui o juiz. Logo na
primeira conferência, todas as imagens de dano, morte, cura, golpe e inimigo
morto bateram com o que aconteceu.

**Recompensas novas com o plugin (03:16 e 03:34):** inimigo morto (+1), sala
nova pelo nome real (+1, impossível de burlar), lugar novo dentro da sala
(+0,2), geo só quando sobe, cura só com o Foco.

## 7. Memória, aprender sempre algo e o controle (14/10, 03:53 → 12:37)

| Data e hora | O que entrou | Ferramenta ou lógica |
|---|---|---|
| 14/10 03:53 | Treino usa ~1,5 h das partidas recentes da mosca (era ~33 min) | com o juiz exato, a experiência dela vale mais |
| 14/10 03:59 | **Olho versão 3: memória dos últimos segundos** | integradores lentos (τ 1 s e 4 s) do brilho da periferia + "quanto a cena mudou" |
| 14/10 04:02 | Primeira mosca com memória (#25, conectoma, do zero) | a memória entra pelas vias de entrada; a fiação real fica igual |
| 14/10 04:08 | **Cada treino parte da melhor versão** do mesmo cérebro e **só disputa quem aprendeu** | pesos copiados ajustando a normalização; ganhos do conectoma recuperados; "nada novo aprendido" sem disputa |
| 14/10 04:17 | #26: a primeira partindo da campeã (#21) | ensaio: validação 0,3607 → 0,3048 na 1ª passada |
| 14/10 12:34 | **Ajudar pelo controle** | o plugin manda as ações acionadas no jogo; teclado ou controle dão no mesmo |
| 14/10 12:37 | `instalar.sh` só lembra da opção da Steam se ela faltar | |

**A memória (03:59).** Até aqui a mosca decidia cada momento lembrando só
~0,15 s, e por isso andava em círculos e insistia em paredes. O olho versão 3
passa a lembrar, de forma resumida, a cena dos últimos segundos, e mede o quanto
a cena de agora difere da lembrada: parada, presa ou em círculos, a cena quase
não muda, e a rede pode aprender a mudar de ideia. De propósito ela **não
lembra das próprias teclas**: na imitação, isso costuma ensinar só a repetir a
última ação.

**Aprender sempre algo (04:08).** Antes, cada desafiante nascia do zero, e o
que a anterior sabia só chegava pelos dados. Agora cada versão começa com os
pesos da melhor do mesmo cérebro (no começo, responde exatamente como ela) e só
vira desafiante se melhorar em dados que o treino não viu. Nenhuma experiência
é jogada fora: partidas, correções e gravações, inclusive de quem perdeu,
entram nos próximos treinos.

**O controle (12:34).** O painel só enxergava o teclado: gravar pelo controle
ensinaria "não fazer nada", e a correção ao vivo não perceberia que você
assumiu. O plugin passou a perguntar ao jogo quais ações estão acionadas
(Pular, Atacar, Esquerda...), venham de onde vierem. A mosca aprende a ação e
continua jogando pelo teclado; as teclas dela, mesmo com o atraso com que o
jogo as vê, nunca contam como suas.

**Uma queda (≈04:07).** A sessão gráfica caiu ("X11 connection broke") e levou
o painel junto, no meio da interrupção da disputa da #25: o placar dela não foi
registrado. O treino que estava rodando terminou sozinho e virou a #26.

## 8. Melhor aproveitamento, combate e o Salão dos Deuses (14/10, 13:08 → 20:13)

| Data e hora | O que entrou | Por quê |
|---|---|---|
| 14/10 13:08 | **Sai o mapa** (ação Tab, hábito, leitor da Bússola) | a mosca não usava o que via e parava de jogar para abri-lo |
| 14/10 13:26 | **Espelho no treino** e **metade do peso** para o que foi julgado pela tela | cada minuto vale quase por dois; a tela perdia golpes e contradizia o plugin |
| 14/10 13:54 | **K dividido em Foco e Magia** | todo K da mosca era segurado: as suas 242 magias por toque viravam cura |
| 14/10 13:57 | **Presa: primeiro tenta escalar**; disputa com desafiante na frente não é interrompida | a meia-volta a afastava de paredes escaláveis; a #26 e a #27 foram interrompidas ganhando |
| 14/10 14:08 | **Pulo segurado no máximo 0,6 s** | para pular de novo agarrada na parede é preciso soltar e apertar |
| 14/10 14:15 | **Banco novo (+1), cura com pouca vida (+0,3 a mais), cair em espinhos/ácido (−1 a mais)** | progresso real, curar quando importa, erro evitável |
| 14/10 14:29 | Primeira gravação pelo **controle** (10 min): as ações chegaram certas | a mosca aprende "Pular", não "botão A" |
| 14/10 18:18 | **Vai e volta pela mesma passagem** (−1) e reflexo de seguir em frente | um vício antigo dela, agora medido pelo nome das salas |
| 14/10 18:22 | **Ponto de partida pela qualidade**, disputa até 30 min para quem está na frente, rodadas vazias não contam | os empates escondiam melhoras pequenas e reais |
| 14/10 18:30 | **Chefe derrotado (+5)** | uma luta longa ganha valia o mesmo que um inimigo comum |
| 14/10 19:35 | Primeiras gravações no **Salão dos Deuses** (Panteão do Mestre, 11 arenas) | combate concentrado |
| 14/10 19:48 | O treino **recupera chefes vencidos** em gravações sem a contagem | a primeira gravação no Salão foi com o plugin antigo: 8 chefes recuperados |
| 14/10 20:13 | **Habilidades raras pesam até 15×** no treino | a magia reproduzida subiu de 20% para 47% das suas |

**O que os dados de combate mostraram (14/10, ~19h).** Comparando as versões com
as suas gravações: ela acertava 2–4 golpes por minuto contra os seus 7, curava
0,2–0,4 vez por minuto contra 1,3, esquivava 3 vezes menos e morria de 6 a 15
vezes mais. A magia praticamente não existia. Daí o foco da tarde: separar a
magia do foco, dar peso às habilidades raras, premiar curar na hora certa e
treinar luta no Salão dos Deuses, onde cada minuto é combate.

**Salão dos Deuses.** Lá a mosca luta contra um chefe de cada vez; você começa a
luta pelo controle, solta, e ela assume. Em cada arena, a última morte é a do
chefe (os ajudantes que ele invoca morrem antes), e o plugin reconhece os chefes
pela lista da própria luta. A #40 venceu a disputa jogando lá.

## 9. Combate em pedaços, jogar sem foco e treinar fora (14/10, 20:55 → 23:45)

| Data e hora | O que entrou | Por quê |
|---|---|---|
| 14/10 20:55 | Desafiante substituída antes do veredito fica registrada como **"substituída"** | a #41 aparecia sem resultado no Supabase |
| 14/10 23:40 | **Dano no chefe (+0,03 por 1%)**, **sombra recuperada (+2)** e **inimigo renascido (+0,1 em vez de +1)** | o +5 no fim de uma luta de minutos quase não chegava aos golpes (o horizonte é de ~3 s); voltar à sombra é progresso; matar o mesmo inimigo de novo dava para farmar |
| 14/10 23:40 | **Teclas pelo plugin**: a mosca joga com o jogo fora de foco | clicar em outra janela parava a mosca |
| 14/10 23:45 | **Treinar em outro computador** (`notebook.py` e `notebook.sh`) | os dados vão por uma release privada do GitHub, um arquivo por sessão; a versão treinada volta pelo Supabase |

**O Wine e a porta das teclas.** A primeira versão das teclas pelo plugin não
funcionou: o painel mandava, o plugin nunca lia (212 KB parados na fila). No
Wine, `UdpClient.Available` é sempre 0. A leitura passou a ser sem bloquear, e
o plugin agora conta o que leu: se a contagem para, o painel volta sozinho ao
XTest em vez de deixar a mosca "apertando" sem efeito.

**Supabase conferido (23:30).** 242 sessões, 46 treinos e 589 partidas. Todas as
referências batem: cada treino tem o modelo no bucket, cada sessão tem os dados,
nenhum arquivo órfão, e os quadros de cada uma das 180 sessões que existem nos
dois lados são iguais. As 62 sessões só no Supabase são partidas antigas da
mosca, cujas telas o treino apaga de propósito; as 6 só locais são as mais
recentes, registradas no próximo treino.

## 10. A sala sem saída e o Salão dos Deuses no automático (19/10 16:22 → 20/10 16:06)

| Data e hora | O que entrou | Por quê |
|---|---|---|
| 19/10 16:22 | **Esc tira a mosca do jogo** (Start no controle, pelo plugin) | no menu de pausa ela saía apertando as opções |
| 20/10 14:20 | **Loop −1,2, presa −1,5, "forçando a parede" (−0,5) e "nada de novo há 1 min" (−0,5)** | o loop era o vício dela (~4,4 por minuto) e a punição de presa quase nunca chegava: o reflexo a salvava antes |
| 20/10 14:44 | **Espinhos: memória das bordas e reflexo de parar nelas**, espinho −2 a mais, loop não conta nas arenas | na arena dos Mantis Lords ela caía 11,7 vezes por minuto (você, 0,21) |
| 20/10 14:44 | **Volta sozinha para a luta** depois de perder | você a colocava de novo na estátua a cada derrota |
| 20/10 15:05 | **Derrota no Salão dos Deuses é morte** | ela acorda do sonho em vez de morrer: a volta não disparava e as derrotas nunca contaram |
| 20/10 15:14 | Volta para a luta **também depois de vencer** | treinar a mesma luta sem parar |
| 20/10 15:58 | Volta para a luta **segurando a mosca parada**, Cima até 4 vezes | às vezes ela se afastava da estátua e saía para o GG_Atrium |
| 20/10 16:06 | **O Cima também levanta o Cavaleiro**, até 8 vezes | ele volta deitado e só levanta com um botão; segurando as teclas dela, ninguém o levantava |

**A sala sem saída (20/10, ~00:20 → ~08:00).** A mosca passou 93% de ~3 h na
Crossroads_18, uma sala escura sem inimigos, andando de um lado para o outro.
As disputas de #52, #56 e #64 foram todas lá: sem dano nem morte possíveis,
vencia quem perdia um pouco menos com os loops, e cada treino ainda copiava
~1,5 h dela dando voltas. Parecia que ela tinha ficado mais burra. Um teste
nas suas telas de depois (que nenhuma versão viu) mostrou que não: a #64
previa o que você fazia tão bem quanto a #50 (erro 0,344 × 0,353) e a #45
(0,345). O cérebro estava bem, o lugar é que não media nada. Você a tirou de
lá, e no Salão dos Deuses a #68 venceu a #64 por +41%.

**Os espinhos dos Mantis Lords.** Ela não pulava neles: andava para fora do
chão seguro, segurando Esquerda ou Direita, e o jogo a devolvia ao meio. A
punição de loop ajudava a empurrá-la para as bordas. Agora o painel guarda
cada borda onde ela caiu e veta andar ou esquivar para lá; como a gravação
guarda a tecla vetada, o treino aprende com ela parando.

**O controle sumiu (20/10 14:45).** Reaberto com o controle já conectado, o
jogo não o via ("Game controller set to None"). No Proton ele só aparece se
conectar com o jogo aberto: desligar e ligar resolve.

## 11. O que o histórico mostrou: cura, um chefe só e o painel (21/10, 00:44 → 01:08)

| Data e hora | O que entrou | Por quê |
|---|---|---|
| 21/10 00:44 | **Silhueta do cérebro** com os 139 mil neurônios | a amostra de 17 mil, sozinha, parecia espalhada |
| 21/10 00:49 | **Painel meio a meio** | um texto longo encolhia o outro cartão (572 × 2684 px) |
| 21/10 00:53 | **Desenho mais simétrico** | o exemplar do FlyWire ficou girado e com a lâmina esquerda dobrada |
| 21/10 01:02 | **Magia até 5×, Foco até 6×**, cura com pouca vida +1,0, punições de magia | ela tocava a magia 11% do tempo e curava 0,01 vez por minuto |
| 21/10 01:08 | **Currículo de chefes** e **a outra arquitetura a cada 3 treinos** | 137 de 142 min na Gruz Mother sem melhorar; o conectoma não vence desde a #46 |
| 21/10 01:30 | **Especialistas por chefe** | um cérebro de 64 interneurônios para mais de 40 chefes aprende um e esquece parte do outro |
| 21/10 01:43 | **Panteões e gravações nos especialistas** | num panteão cada chefe tem a sua sala: a gravação se divide sozinha, e cada luta conta para o especialista dela |
| 21/10 03:10 | **Panteões recomeçam sozinhos** e o painel avisa quando ela está pronta para um | o que ela aprende na estátua vale no panteão (a mesma sala), mas lá ela chega machucada da luta anterior |
| 21/10 03:20 | Treino de especialista **não cai mais** com a gravação dela crescendo no meio | o segundo especialista da Gruz Mother falhou assim |

**Da estátua para o panteão.** Cada chefe do panteão usa a mesma sala da
estátua dele, então o especialista treinado na estátua já joga no panteão. A
diferença é que no panteão a vida passa de uma luta para a outra: ela começa
machucada, o que a estátua nunca mostra. Por isso o panteão também treina os
especialistas, e por isso a cura importa tanto.

**A contagem de partidas estava errada.** O Supabase devolve no máximo 1.000
linhas por consulta: o "1.000 partidas" das atualizações anteriores era o
limite, não o total. Contando de 1.000 em 1.000: 1.225 partidas, ~23,9 h.

**Especialistas.** O cérebro não sabe qual chefe enfrenta (só vê a tela e
lembra ~4 s) e não aprende durante o jogo: aprende em lotes, a cada treino.
Cada arena agora tem uma versão própria, que parte da campeã geral e é afinada
só com as lutas dali. No ensaio da Gruz Mother (~126 mil quadros da arena), a
validação foi de 0,377 para 0,130. A maior parte desses quadros é dela lutando:
o especialista refina o estilo dela, dando mais peso às tentativas que deram
certo, mas o que mais ensina continuam sendo lutas suas contra cada chefe.

**Você × ela nas arenas (29 min seus, 142 dela).** Por minuto: golpes 54 × 19,
dano tomado 3,9 × 10,1, curas 2,7 × 0,01, chefes vencidos 1,8 × 0,3. Ela tocava
a magia 11% do tempo (você, quase nunca) e segurava o Foco 1% (você, 6%): a
Magia pesava até 15× no treino desde 14/10 20:13, e a alma ia toda para ela.

**Gruz Mother.** 167 lutas, 44 vitórias (26%). Nas que ela perdia, já tinha
tirado em média 66% da vida do chefe: chegava perto e morria, justamente onde
curar faria diferença. Em ~2 h na mesma luta, nada melhorou (≈0,4 vitória e
≈10 danos por minuto). Ela aprende sobretudo imitando você, e você tinha só
3 min de exemplo contra esse chefe: repetir a luta dá treino, não ensino.

**Ferir o chefe não estava inflado.** A suspeita era o Salão aumentar a vida do
chefe depois do primeiro golpe. Medido: nas lutas vencidas, ~96% do chefe por
luta, como deveria. A média alta vinha das muitas derrotas perto do fim.

## 12. Presa no salão, um chefe até o fim e um painel de chefes (21/10, 03:45 → 16:46)

| Data e hora | O que entrou | Por quê |
|---|---|---|
| 21/10 03:45 | Painel de evolução lê **todas** as partidas, de 1.000 em 1.000, e mostra currículo e especialistas | lia só as primeiras 1.000 (o limite da consulta) |
| 21/10 04:08 | **Ela não sai da sala das estátuas**: perto de uma saída, andar, esquivar ou investir para lá é vetado | a única saída que ela usava era a da esquerda, até o GG_Atrium, e lá ficava perdida |
| 21/10 04:11 | Botão **"Só no salão"** no painel | ligar e desligar essa trava |
| 21/10 14:54 | **Currículo sem pular nem revisar** | a Gruz Mother foi pulada por tempo; com um especialista por chefe, treinar um não faz esquecer o outro |
| 21/10 15:02 | **Painel de chefes** (`chefes.py`): cada chefe, suas lutas e as dela | % do chefe tirado por luta, vitórias nas últimas 10, dano tomado, você × ela por minuto |
| 21/10 15:10 | Currículo, panteões e especialistas só no painel de chefes | a Evolução fica com a melhora versão a versão |
| 21/10 16:46 | **Treino espera memória livre** | às 16:41 um treino (~3,5 GB) somado a outro programa (~4 GB) esgotou os 14 GB, e o sistema fechou o jogo |

## 13. Lutar melhor: domínio de verdade, parede e mira (21/10, 21:38 → 23:29)

| Data e hora | O que entrou | Por quê |
|---|---|---|
| 21/10 21:38 | **Especialista candidato reveza** as lutas com o atual e sai assim que não puder mais alcançá-lo | o especialista da Gruz Mother que vencia 7 de 10 (#80) ficou de fora enquanto um candidato (#104) perdia 6 de 6 |
| 21/10 22:03 | **Domínio: 10 vitórias dela, sem a sua ajuda, no Sintonizado**, e o cérebro que venceu fica guardado em `especialistas/dominados/` | "7 das últimas 10" podia vir de sorte; vitória com a sua ajuda não é dela |
| 21/10 23:00 | **Reflexo da parede**: esquiva contra uma parede já batida é vetada; esquiva (−0,1) e golpe (−0,05) na parede punidos | em 53 min de luta: 92 esquivas por minuto, 58% contra a parede; 140 golpes por minuto, só 8% acertando |
| 21/10 23:29 | **Reflexo de mira**: golpe com o inimigo fora do alcance é vetado; com ele atrás, ela vira; bola de fogo sem o inimigo na frente também é vetada. Golpe no vazio −0,05. No especialista, as suas lutas passam a pesar 2× e as dela 0,5× | o especialista da Gruz Mother imitava o próprio spam: Atacar e Esquiva em ~90% dos quadros |

**O problema era o jeito de lutar.** Esquiva e golpe sem parar, virada para a
parede ou para o lado errado, em vez de desviar, acertar e usar a magia na hora
certa. Os dois reflexos novos usam o que o plugin sabe: a posição real do
Cavaleiro e, desde 23:29, a do inimigo vivo mais perto e para onde o Cavaleiro
olha. O cérebro continua vendo só a tela; os reflexos, não (seção 15).

## 14. Nome novo (24/10, 20:50 → 23:28)

| Data e hora | O que entrou |
|---|---|
| 24/10 20:50 | **README**: a ideia, como funciona, como rodar e os créditos |
| 24/10 23:20 | O projeto vira **Mosca Knight** (no GitHub, `mosca-jogadora` → `mosca-knight`) |
| 24/10 23:28 | Os atalhos acham o painel mesmo com espaço no caminho da pasta |

## 15. O aprendizado é realista? (revisão de 06/12)

Lendo o código inteiro, a pergunta "é assim que uma mosca aprende?" tem duas
respostas: boa parte da **estrutura do cérebro** é da mosca; o **jeito de
aprender** não é.

| Parte | É da mosca? | Por quê |
|---|---|---|
| Olho | Perto | 18 × 32 blocos na periferia (576), contra ~750 omatídeos por olho na Drosophila; brilho e movimento, os canais que ela mais usa; memória de 1 s e 4 s. Diferenças: tons de cinza (ela vê UV, azul e verde), 30 quadros por segundo (ela percebe bem mais rápido) e uma tela plana em vez de quase 360° |
| Fiação central | Sim | 654 grupos visuais, 1.500 centrais e 932 descendentes, com as ligações e os sinais (excitatório e inibitório) reais do FlyWire v783. O treino só ajusta o ganho de cada grupo |
| Entrada e saída do conectoma | Não | Do olho até os grupos visuais e dos descendentes até as teclas, as camadas são aprendidas, sem fiação real. A de entrada faz o papel do lobo óptico, que tem cerca de 2/3 dos neurônios da mosca |
| Grupos em vez de neurônios | Simplificado | Cada tipo celular de cada lado vira uma unidade. No corpo de cogumelo, onde a mosca de verdade aprende, milhares de células de Kenyon viram poucos grupos |
| Como aprende | Não | Retropropagação com Adam, em lotes, entre as sessões. Na mosca, a dopamina muda sinapses específicas do corpo de cogumelo, aos poucos e durante a experiência |
| Com quem aprende | Não | Quase tudo vem de imitar você. A dopamina como "surpresa" (a vantagem do AWR) é uma analogia: aqui ela decide quanto pesa cada quadro imitado |
| Dopamina no painel | Ilustração | Os PAM e PPL1 acendem com os eventos do jogo, mas não participam do treino |
| Corpo 3D | Ilustração | A mosca do NeuroMechFly repete as teclas que o cérebro já mandou; as teclas não saem das patas |
| Reflexos | Em parte | Parar na beira, mudar de ideia e escapar lembram reflexos de inseto. Mas os de parede e de mira usam a posição exata do Cavaleiro e do inimigo, que vem do plugin, não da tela |

**Como contar isso.** Nenhuma mosca de verdade aprende a lutar contra um chefe:
ela aprende associações simples (um cheiro com um choque, uma cor com calor) em
poucas tentativas. O projeto é um **agente inspirado na mosca**, com o olho e a
fiação central dela, que aprende como uma IA aprende. E, nas arenas, desde
21/10 23:29, "ela joga só vendo a tela" vale para o cérebro, não para os reflexos.

**Ela consegue derrotar chefes?** Os fáceis, sim: a Gruz Mother (44 vitórias em
167 lutas até 21/10 03:20; o especialista #80 chegou a 7 de 10) e o Soul Warrior
(2 de 10). Na média das arenas, 0,3 chefe por minuto contra 1,8 seu. Viáveis no
Sintonizado: Vengefly King, Gruz Mother, False Knight, Massive Moss Charger e
Brooding Mawlek. Difíceis: Hornet, Soul Master e Nailmasters. Improváveis com o
desenho atual: Mantis Lords (ela caía nos espinhos 11,7 vezes por minuto), Traitor
Lord, Grimm e daí para cima. A revisão achou quatro motivos para ela empacar:

1. **Ela nunca experimentava.** A tecla saía sempre que a vontade passava de 50%:
   na mesma situação, a mesma ação. A vantagem só aprende com o que varia, então
   as lutas dela só confirmavam o que ela já fazia (2 h na Gruz Mother sem melhorar).
2. **O treino escolhia por imitação, não por luta.** O especialista era validado
   com todos os quadros da arena, quase todos dela, e só virava candidato se
   previsse aquelas teclas melhor que a base. Ganhava quem repetia melhor o
   próprio spam, e um cérebro que lutasse melhor fazendo diferente era barrado
   antes de lutar.
3. **O retorno esperado era cego para a luta.** O estimador via só a periferia do
   olho: não sabia se ela tinha 1 máscara ou 5, nem se o chefe estava quase morto.
4. **As teclas saem com atraso.** A vontade de cada tecla passa por uma média que
   guarda 75% do quadro anterior: com 70% de vontade, leva ~5 quadros (~170 ms)
   para virar tecla. Ficou para depois (Próximos passos).

## 16. Três mudanças para ganhar de chefe (06/12, 21:15)

| Data e hora | O que mudou | Por quê |
|---|---|---|
| 06/12 21:15 | **Teclas sorteadas nas arenas** (`DecisaoSorteada`, em `mosca/cerebro.py`) | ela fazia sempre a mesma coisa na mesma situação |
| 06/12 21:15 | **Retorno esperado com o estado do jogo** (`valores_esperados`, em `treinar.py`) | o estimador não sabia a vida, a alma nem quanto do chefe já tinha saído |
| 06/12 21:15 | **Especialista validado pelas suas lutas e sem o filtro de imitação** (`treinar.py`) | ganhava o especialista que repetia o próprio spam |

**O sorteio.** Nas arenas, com ela jogando, cada tecla é sorteada pela vontade do
cérebro. A temperatura (0,5) concentra o sorteio nas decisões em dúvida: com 95%
ou 5% de vontade quase nada muda; com 60%, ela aperta ~69% das vezes. Cada
sorteio vale 0,2 s, para a tecla não piscar, e de um par oposto sorteado junto
fica o de mais vontade. O sorteio vem antes dos reflexos, que continuam vetando,
e a gravação guarda a tecla que foi ao jogo: o treino vê o que ela fez de fato.
Fora das arenas nada muda. `DecisaoSorteada.TEMPERATURA = 0` volta ao limiar fixo.

**O retorno esperado.** O plugin já mandava, quadro a quadro, a vida, a alma e um
contador do dano em chefes (em milésimos da vida de cada um). O treino agora tira
disso 7 medidas por quadro: plugin ligado, vida, vida baixa (até 2 máscaras),
alma, alma para uma cura (33), na arena e a fração do chefe tirada desde a
entrada na arena. A rede não recebe nada disso: só o juiz que diz quanto cada
quadro foi melhor ou pior que o esperado. Cada treino calcula dois estimadores,
só a tela e tela + estado, e usa o que errar menos. O log e o Supabase guardam
quanto cada um explicou.

**Medido nas lutas de 14/10** (as que estão no notebook, ~18 min de arena): só a
tela explicava 19,2% da variação do retorno; com o estado, 17,8%. Com a regra de
hoje (derrota no Salão = −8, marcada pela vida zerando), 11,2% e 11,8%. Só na
arena da Gruz Mother, 0,7% e −0,1%. Ou seja, nesses dados o estado quase não
ajuda, e o treino fica com o estimador de antes. Mas eles são de antes do dano no
chefe (14/10 23:40) e da derrota contada no Salão (20/10 15:05), justamente os
sinais que o estado deveria explicar. A resposta vem do log dos próximos treinos
no PC do jogo.

**O especialista.** A validação, que escolhe a melhor época e o ponto de partida,
passa a usar só as suas lutas na arena, se houver pelo menos ~10 s delas na parte
de validação; senão, todos os quadros, como antes. E ele não precisa mais imitar
melhor que a base para virar candidato: fica a melhor época treinada, e quem
decide são as 10 lutas de avaliação, revezadas com o especialista atual.

**Testado.** 231 testes passando, 12 deles novos: o sorteio, o estado do jogo, o
estimador escolhido, a validação e o especialista sem filtro. Num ensaio com as
gravações do notebook, o treino do especialista da Gruz Mother rodou inteiro:
validou com 172 quadros seus (de 3.027), partiu da #45, melhorou a validação de
0,658 para 0,435 e virou candidato. Ainda não jogou: falta testar no PC do jogo.

## 17. O treino no notebook e o que o Supabase guardava (06/12, 21:29 → 21:55)

**O treino #138.** Rodado no notebook com o código novo (commit `ab9d4d0`) e o que
havia ali: 175 sessões, todas até 14/10. A release "dados-treino" do GitHub para
nessa data; o resto está no PC do jogo.

- **Retorno esperado:** só a tela explicou 15,2% da variação; com o estado do
  jogo, 17,3%. Com todos os dados de 14/10, inclusive fora das arenas, foi a
  primeira vez que o treino escolheu o estimador com o estado.
- **Ponto de partida:** as versões recentes do Supabase (#130, #136 e #137) foram
  pior na validação (~0,51) que a #47 (0,348). A validação usa as gravações de
  14/10, e elas, treinadas em muito mais luta, já não imitam tão bem aquele jogo.
  Partiu da #47 e chegou a 0,344 na 1ª época (227.757 quadros de treino, 223 s).
- **Descartada (21:55).** Ela ficou registrada no Supabase como a desafiante mais
  recente, mas treinou só com dados de outubro e devia perder para a #130, que
  treinou com muito mais luta. Para não gastar tempo de disputa, o torneio dela
  foi marcado como "descartada" (o painel de evolução mostra assim), e a cópia
  do notebook voltou a ser a #47.

**O `trazer` não achava nada desde 21/10.** Ao conferir que a #138 estava fora, a
consulta do `notebook.py trazer` devolveu a #47, de 16/10. Desde 21/10 01:30, todo
treino guarda `"especialista": null` quando não é de uma arena, e o filtro
`config->especialista=is.null` não trata esse null do JSON como nulo. Resultado:
nenhum treino geral depois de 21/10 passava, e o `trazer` sempre respondia "Nada
novo". Com `->>`, que lê o campo como texto, ele passa a achar a #137 (15/11, 368
sessões, treinada sem as partidas dela), a mais recente que nunca disputou. Se
ela ainda não estiver no PC do jogo, o próximo `trazer` a leva.

**O que o Supabase guardava de 22/10 a 15/11.** O diário parou em 21/10 e o git em
24/10. Por dia, as partidas dela:

| Dia | Min de jogo | Mortes/min | Danos/min | Acertos/min | Curas/min |
|---|---|---|---|---|---|
| 20/10 | 557 | 0,16 | 1,9 | 2,6 | 0,01 |
| 21/10 | 618 | 1,01 | 9,8 | 9,8 | 0,07 |
| 22/10 | 166 | 1,08 | 10,9 | 8,7 | 0,32 |
| 25/10 | 33 | 1,49 | 13,5 | 3,5 | 0,21 |
| 28/10 | 202 | 0,97 | 9,2 | 3,5 | 0,25 |
| 15/11 | 15 | 1,31 | 12,6 | 4,1 | 0,20 |

O salto de 20 para 21/10 não é piora: desde 20/10 15:05 perder no Salão conta como
morte, e a partir dali ela passou quase todo o tempo em lutas de chefe. A cura
apareceu depois do Foco a 6× (21/10 01:02): de 0,01 a 0,07 para 0,2 a 0,3 por
minuto, ainda longe dos seus 2,7 nas arenas.

**Especialistas treinados** (sala de cada um; as vitórias de cada um ficam no PC do
jogo, que esta revisão não leu):

| Arena (sala) | Treinos | Quando |
|---|---|---|
| Gruz Mother (`GG_Gruz_Mother`) | #80, #84, #104, #114, #117, #118 | 21/10 |
| Gruz Mother (`GG_Gruz_Mother_V`) | #86, #90, #94, #98 | 21/10 |
| Mantis Lords (`GG_Mantis_Lords_V`) | #79 | 21/10 |
| Uumuu (`GG_Uumuu_V`) | #85, #87 a #89 | 21/10 |
| Soul Warrior (`GG_Mage_Knight_V`) | #95 a #97, #99 | 21/10 |
| Hollow Knight (`GG_Hollow_Knight`) | #92, #93 | 21/10 |
| Massive Moss Charger (`GG_Mega_Moss_Charger`) | #106 a #108, #110, #111, #115, #116 | 21/10 |
| Vengefly King (`GG_Vengefly`) | #120, #121, #124 a #127 (conectoma); #129, #131 a #134 (mlp) | 22/10 → 28/10 |

**A vitória da #130 provavelmente foi fora das lutas.** As rodadas das duas ficaram
quase constantes, entre −1,8 e −2,4 por minuto: é o que dá a punição "nada de novo
há 1 min" (−0,5 a cada 15 s, só fora do Salão dos Deuses), sem dano nem golpe.
Como na sala sem saída de 20/10 (seção 10), o torneio mediu pouco ali. As
disputas seguintes (#135 e #136), a −8 a −10 por minuto, já foram em luta.

---

## O que se aprendeu no caminho

- **Recompensa errada ensina errado, e em silêncio.** Quase todo problema do
  comportamento da mosca veio de um estímulo mal medido, não do cérebro. As
  imagens de `diagnostico/` (desde 13/10 22:37) foram o que revelou cada um.
- **O torneio protegeu a mosca dos próprios erros do projeto.** Versões
  treinadas com dados ruins perderam a disputa e nunca jogaram como campeãs.
- **O cérebro real compete bem.** Das cinco trocas de campeã pelo torneio, três
  foram do conectoma (#15, #21, #40) e duas da rede inventada com memória (#29,
  #35).
- **Medir certo vale tanto quanto aprender.** Muitas desafiantes empataram: o
  placar oscila muito (uma morte vale −8), e melhoras pequenas não apareciam.
  Dar mais tempo a quem está na frente e partir da melhor candidata, mesmo sem
  vitória, fez o progresso pequeno se acumular.
- **O que funciona nos testes pode não funcionar no Wine.** A porta das teclas
  passava em todos os testes e não lia nada dentro do jogo. Por isso o caminho
  novo agora confirma que funciona (a contagem de lidos) e tem volta automática.
- **O lugar decide o placar.** Numa sala sem inimigos, o torneio não mede
  nada e o treino copia o vício. Para saber se uma versão ficou pior, o teste
  justo é nas mesmas telas, que nenhuma viu.
- **Um peso de treino corrige um problema e pode criar outro.** A Magia a 15×
  fez a magia aparecer (14/10), e uma semana depois era ela que não deixava
  alma para curar.
- **Um número redondo merece desconfiança.** "1.000 partidas" duas vezes
  seguidas era o limite da consulta, não o total.
- **Um bloqueio precisa de saída.** Segurar as teclas da mosca na volta da luta
  travou tudo: o Cavaleiro deitado esperava um botão que ninguém apertava.
- **Dados limpos antes de cérebro maior.** A memória só entrou depois que o
  juiz ficou exato: com recompensas erradas, um cérebro melhor só aprenderia o
  erro mais rápido.
- **Ela só aprende com o que varia.** Com o limiar fixo, ela repetia a mesma
  escolha na mesma situação, e o treino não tinha como saber se outra daria
  mais certo.
- **O critério de escolha também ensina.** Validar o especialista pelas lutas
  dela premiava quem repetia o próprio spam, e o filtro de imitação barrava,
  antes da luta, quem lutava diferente.
- **Medir antes de afirmar.** O estado do jogo parecia uma melhora óbvia para o
  retorno esperado; nas lutas de 14/10 ele quase não ajudou. Por isso o treino
  passou a escolher o estimador pelos dados, em vez de trocar no escuro.
- **Um reflexo com informação de dentro do jogo ajuda a lutar, mas muda a
  história.** Nas arenas, a mira e a parede usam a posição que vem do plugin:
  vale dizer isso quando contar que ela joga só vendo a tela.
- **Um filtro que nunca acha nada não dá erro.** Por mais de um mês o `trazer`
  respondeu "Nada novo" com toda a calma, porque a consulta não deixava passar
  nenhum treino.

## Próximos passos

1. **Levar as mudanças de 06/12 ao PC do jogo e conferir.** No log de cada
   treino, a linha "retorno esperado: só a tela explica X%, com o estado do jogo
   Y%"; no do especialista, "validação só com as suas lutas"; no painel de
   chefes, as vitórias por luta antes e depois de 06/12.
2. **A #137 no PC do jogo:** com o `trazer` consertado, ele leva a #137 (15/11,
   treinada sem as partidas dela) para disputar com a #130, se ela ainda não
   estiver lá. Se ela não deve disputar, marcar o torneio dela no Supabase, como
   foi feito com a #138.
3. **Exemplos seus por chefe:** algumas lutas inteiras contra o chefe atual do
   currículo (Ctrl+Alt+G), curando com pouca vida em vez de soltar magia. É o
   que mais ensina, e agora também é o que escolhe o especialista: sem lutas
   suas na arena, a validação volta a ser com tudo. Na Gruz Mother eram ~3 min
   (21/10).
4. **Proteger o torneio de salas sem nada** e julgar pelas métricas de luta
   (dano no chefe e derrotas por minuto), com as rodadas no mesmo chefe. A
   vitória da #130 (28/10) provavelmente foi fora das lutas.
5. **Ajustar o sorteio se precisar:** `TEMPERATURA` (0,5) e `JANELA_S` (0,2 s)
   em `mosca/cerebro.py`. Errática demais: abaixar; sem variar: subir; 0 desliga.
6. **Atraso das teclas:** a média que suaviza a vontade atrasa a decisão em 3 a 7
   quadros. Tirar essa média do que vai ao jogo (deixar só no desenho).
7. **README e vídeo:** ajustar "ela joga só vendo a tela" (os reflexos de parede
   e de mira usam o plugin) e dizer que o corpo 3D e a dopamina do painel são
   ilustração (seção 15).
8. **Release "dados-treino":** o repositório ficou público em 24/10, e a release
   com as gravações e o conectoma também; o `notebook.py` ainda diz que ela é
   privada. Ela também só tem dados até 14/10: rodar o `notebook.py enviar` no PC
   do jogo antes de treinar no notebook.
9. **Conferir no jogo o currículo:** a troca de estátua (o plugin leva o
   Cavaleiro até ela) ainda não foi vista funcionando; o log do BepInEx diz
   quantas estátuas ele achou e a luta de cada volta.
10. **Cura:** subiu para 0,2 a 0,3 por minuto depois do Foco a 6× (seção 17),
    ainda longe dos seus 2,7 nas arenas.
11. **Bordas de espinho por esquiva:** uma queda depois de uma esquiva marca a
    borda onde a esquiva começou, mais para dentro que a real.
