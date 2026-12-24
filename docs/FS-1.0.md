# FluxStyle 1.0

Estado: implementado em [`std/fluxstyle.assis`](../std/fluxstyle.assis), testado em
[`tests/test-fluxstyle-10.py`](../tests/test-fluxstyle-10.py) (a suíte do 0.6 roda de novo com o cabeçalho 1.0).
Fecha o plano "FluxStyle e SansSCript 1.0: 3D em tempo real".

```fxs
fluxstyle 1.0;
```

## O que a 1.0 promete

- **Nada novo, nada removido.** `fluxstyle 1.0;` aceita exatamente o que `fluxstyle 0.6;` aceita, com o mesmo
  resultado. Os arquivos 0.1 a 0.6 continuam válidos e iguais.
- **Estável.** Ids de propriedade, nomes, domínios, códigos de erro e limites desta página não mudam em nenhuma 1.x.
  Uma 1.x só acrescenta (propriedades, entradas, seletores), sempre atrás de um cabeçalho novo (`fluxstyle 1.1;`).
- **Sem prioridade entre seletores.** Dois produtores da mesma propriedade no mesmo nó continuam `F302`. Para trocar
  uma cor por classe, use regras que não se sobrepõem (`.peca:not(.escolhida)` e `.escolhida`).
- Cabeçalho desconhecido (`fluxstyle 0.7;`, `1.1;`, `2.0;`) é `F102`.

## Onde está cada parte

| Parte | Desde | Referência |
| --- | --- | --- |
| `flow`, `input`, `let`, `->`, `bind`, estados (`self.hovered`, `self.focused`, `state(...)`) | 0.1 | [referência 0.1](especificacao/10-fluxstyle-referencia.md) |
| Seletores completos, `token`, `extends`/`override`, `mix`, grade, blocos `style` | 0.2 | [FS-0.2](FS-0.2.md) |
| Molas do SansSCript em `target.scale/rotate/opacity` | 0.3 | [FS-0.3](FS-0.3.md) |
| Seletor de componente `x-nome` | 0.4 | [FS-0.4](FS-0.4.md) |
| Transformações 3D dos nós de cena | 0.5 | [FS-0.5](FS-0.5.md) |
| Material, luz, câmera e fundo da cena | 0.6 | [FS-0.6](FS-0.6.md) |

## Todas as propriedades

Atalho = nome curto aceito nos blocos `style`. As de 30 em diante valem nos nós de uma `scene` do HTDL 0.7.

| Id | Propriedade | Atalho | Tipo | Desde |
| --- | --- | --- | --- | --- |
| 1 | `layout.width` | `width` | comprimento | 0.1 |
| 2 | `layout.height` | `height` | comprimento | 0.1 |
| 3 | `layout.padding` | `padding` | comprimento | 0.1 |
| 4 | `layout.children` | `children` | `block()`, `row(...)`, `column(...)`; `grid(...)` desde 0.2 | 0.1 |
| 5 | `layout.align` | `align` | alinhamento | 0.1 |
| 6 | `layout.overflow` | `overflow` | `visible`, `clip`, `scroll` | 0.1 |
| 7 | `paint.background` | `background` | cor | 0.1 |
| 8 | `paint.text` | `color` | cor | 0.1 |
| 9 | `paint.radius` | `radius` | comprimento | 0.1 |
| 10 | `paint.opacity` | `opacity` | número 0 a 1 | 0.1 |
| 11 | `text.size` | `fontSize` | comprimento | 0.1 |
| 12 | `text.weight` | `fontWeight` | número | 0.1 |
| 13 | `text.align` | `textAlign` | alinhamento | 0.1 |
| 14 | `target.offsetX` | `offsetX` | comprimento | 0.1 |
| 15 | `target.offsetY` | `offsetY` | comprimento | 0.1 |
| 16 | `layout.minWidth` | `minWidth` | comprimento | 0.2 |
| 17 | `layout.maxWidth` | `maxWidth` | comprimento | 0.2 |
| 18 | `layout.minHeight` | `minHeight` | comprimento | 0.2 |
| 19 | `layout.maxHeight` | `maxHeight` | comprimento | 0.2 |
| 20 | `layout.margin` | `margin` | comprimento | 0.2 |
| 21 | `layout.grow` | `grow` | número | 0.2 |
| 22 | `paint.borderWidth` | `borderWidth` | comprimento | 0.2 |
| 23 | `paint.borderColor` | `borderColor` | cor | 0.2 |
| 24 | `text.lineHeight` | `lineHeight` | número | 0.2 |
| 25 | `layout.justify` | `justify` | alinhamento | 0.2 |
| 26 | `layout.wrap` | `wrap` | `bool` | 0.2 |
| 27 | `target.scale` | `scale` | número 0 a 16 | 0.3 |
| 28 | `target.rotate` | `rotate` | graus | 0.3 |
| 29 | `target.opacity` | — | número 0 a 1 | 0.3 |
| 30–32 | `target.x/y/z` | `x`, `y`, `z` | unidades de cena, ±30000 | 0.5 |
| 33–35 | `target.rotateX/Y/Z` | `rotateX`… | graus, ±3600 | 0.5 |
| 36–38 | `target.scaleX/Y/Z` | `scaleX`… | 0 a 16 | 0.5 |
| 39 | `material.color` | — | cor | 0.6 |
| 40 | `material.emissive` | — | cor | 0.6 |
| 41 | `material.roughness` | — | 0 a 1 | 0.6 |
| 42 | `light.color` | — | cor | 0.6 |
| 43 | `light.intensity` | — | 0 a 16 | 0.6 |
| 44 | `light.range` | — | 0 a 30000 | 0.6 |
| 45 | `light.angle` | — | 1 a 179 graus | 0.6 |
| 46 | `camera.fov` | — | 10 a 170 graus | 0.6 |
| 47 | `camera.near` | — | > 0 até 30000 | 0.6 |
| 48 | `camera.far` | — | > 0 até 30000 | 0.6 |
| 49 | `camera.active` | — | `bool` | 0.6 |
| 50 | `scene.background` | — | cor | 0.6 |

Domínios, valores padrão e erros de cada propriedade estão na página da versão em que ela entrou. `Style` guarda 50
propriedades; `commit` aceita 15, 26, 29, 38 ou 50 valores.

## O que o navegador faz com a 1.0 (AssisBrowser 1.0)

- Desenha as cenas por software, em inteiros: mesmo resultado em toda máquina.
- Os `model` com `alt` entram na árvore de acessibilidade como "objeto 3D"; Tab, setas e Enter escolhem e movem.
- Recorta os `model` fora da vista e baixa a resolução da cena quando um quadro passa de 20 ms.
- O AssisWeb recebe `onClick` em `model` e `onRest` na `scene` (o mundo do SansSCript parou).

## Depois da 1.0

Texturas, `.glb` pela rede, transparência com ordenação de triângulos e propriedades de animação por quadro-chave.
