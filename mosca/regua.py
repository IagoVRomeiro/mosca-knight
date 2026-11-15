"""A régua das disputas: pontos por luta de chefe.

Quem joga (a campeã ou a desafiante, o especialista ou o candidato) é decidido
pelo que cada um fez nas lutas: quanto do chefe tirou (0 a 100) e, vencendo,
PONTOS_VITORIA a mais. Até 15/11 a régua era outra: recompensa por minuto no
torneio e vitórias em 10 lutas nos especialistas. Medido nas lutas dela:

- por minuto, morrer devagar parecia melhora: no Vengefly, de 21/10 a 28/10, a
  recompensa foi de -71 para -53 por minuto enquanto o que ela tirava do chefe
  caía de 11,7% para 4,7% por luta (as lutas só ficaram mais longas);
- vitória não mede nada enquanto ela quase não vence (0 em 356 lutas no
  Vengefly), e 0 contra 0 contava como "pelo menos tanto quanto o rival": 6 dos
  10 especialistas em uso assumiram sem nenhuma vitória.

Numa luta com vários chefes (Mantis Lords, Nailmasters…), 100 é um chefe inteiro.
"""

import numpy as np

PONTOS_VITORIA = 50.0  # a mais numa luta vencida (o chefe inteiro vale 100)
MARGEM = 5.0  # pontos por luta: menos que isto de diferença não decide nada


def pontos_da_luta(venceu, chefe=None):
    """Pontos de uma luta. `chefe`: quanto do chefe ela tirou, em % (None se o
    plugin não mandou: aí só a vitória conta)."""
    if venceu:
        return 100.0 + PONTOS_VITORIA
    return float(np.clip(chefe, 0.0, 100.0)) if chefe is not None else 0.0


def comparar(novas, rivais):
    """`novas` e `rivais`: [(arena, pontos)] de cada lado. Devolve (diferença de
    pontos por luta, erro padrão dela, lutas comparáveis de cada lado).

    Só se compara dentro da mesma arena (um chefe difícil de um lado e um fácil
    do outro não medem nada): contam as arenas com 2+ lutas de cada lado, cada
    uma pesando pelo número de lutas que os dois têm nela."""
    diferenca = variancia = 0.0
    lutas = 0
    for arena in {a for a, _ in novas}:
        n = np.array([p for a, p in novas if a == arena], float)
        r = np.array([p for a, p in rivais if a == arena], float)
        if len(n) < 2 or len(r) < 2:
            continue
        peso = min(len(n), len(r))
        diferenca += peso * (n.mean() - r.mean())
        variancia += peso**2 * (n.var(ddof=1) / len(n) + r.var(ddof=1) / len(r))
        lutas += peso
    if not lutas:
        return 0.0, float("inf"), 0
    return diferenca / lutas, float(np.sqrt(variancia)) / lutas, lutas


def media(lutas):
    """Pontos por luta de um lado ([(arena, pontos)]); 0 sem lutas."""
    return float(np.mean([p for _, p in lutas])) if lutas else 0.0


def veredito(novas, rivais, minimo, maximo, maximo_na_frente):
    """"venceu", "perdeu" ou None (ainda não dá para dizer), para quem fez `novas`.

    Com `minimo` lutas comparáveis de cada lado:
    - vence com mais de MARGEM pontos por luta a mais E a diferença maior que 2x
      a incerteza (a variação entre as lutas): não ganha por sorte, e empate não
      promove;
    - perde com MARGEM a menos E a diferença maior que 2x a incerteza (não perde
      por azar), ou chegando a `maximo` sem vencer; se nessa hora estiver mais de
      MARGEM na frente, segue até `maximo_na_frente` (mais lutas, menos incerteza).
    """
    diferenca, incerteza, lutas = comparar(novas, rivais)
    if lutas < minimo:
        return None
    if diferenca > MARGEM and diferenca > 2 * incerteza:
        return "venceu"
    if diferenca < -MARGEM and -diferenca > 2 * incerteza:
        return "perdeu"
    if lutas >= maximo:
        if diferenca > MARGEM and lutas < maximo_na_frente:
            return None
        return "perdeu"
    return None
