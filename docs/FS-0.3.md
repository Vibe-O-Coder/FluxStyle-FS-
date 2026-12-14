# FluxStyle 0.3

Estado: implementado em [`std/fluxstyle.assis`](../std/fluxstyle.assis) e testado em
[`tests/test-fluxstyle-02.py`](../tests/test-fluxstyle-02.py) (`test_fs03_transform_targets`).
É o [FS 0.2](FS-0.2.md) mais três destinos de apresentação, pensados para o
[SansSCript 0.2](https://github.com/Vibe-O-Coder/SansSCript-SSC-/blob/main/docs/SSC-0.2.md), que controla a física
(o movimento até esses destinos). Todo arquivo 0.1 e 0.2 continua válido e com o mesmo resultado.

```fxs
fluxstyle 0.3;

flow Card {
    input expanded: bool = state("card.expanded", false);
    input hovered: bool = self.hovered;
    choose(expanded, -8px, 0px) -> target.offsetY;
    choose(hovered, 1.04, 1) -> target.scale;
    choose(expanded, 2deg, 0deg) -> target.rotate;
    1 -> target.opacity;
}

bind .card to Card;
```

## O que muda

| Propriedade | Atalho no `style` | Tipo | Domínio | Id |
| --- | --- | --- | --- | --- |
| `target.scale` | `scale` | `number` (multiplicador; 1 = tamanho do layout) | 0 a 16 | 27 |
| `target.rotate` | `rotate` | `number` em graus, sentido horário | −3600 a 3600 | 28 |
| `target.opacity` | (só o nome completo) | `number` | 0 a 1 | 29 |

- `deg` passa a ser aceito como sufixo de número (`2deg` é o número 2). É só leitura: o tipo continua `number`.
- Como `target.offsetX`/`offsetY`, os três são destinos de **apresentação**: não mudam layout nem semântica.
  Escala e rotação são em torno do centro da caixa; `target.opacity` multiplica `paint.opacity`.
- Sem SansSCript ligado ao nó, o compositor aplica o destino direto (cláusula C7 do contrato).
  Com SansSCript, uma mola leva a apresentação até ele.
- Valores fora do domínio são `F404`. Sem o cabeçalho `fluxstyle 0.3;`, os nomes novos são `F202`
  e `deg` é `F201`.

## Integração no navegador

`Style` agora guarda 29 propriedades e `commit` aceita 15, 26 ou 29 valores. O `pageframe` do AssisScript
ainda não desenha escala, rotação nem opacidade de apresentação; isso fica com o navegador.
