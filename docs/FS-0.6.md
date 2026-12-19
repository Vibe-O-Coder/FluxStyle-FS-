# FluxStyle 0.6

Estado: implementado em [`std/fluxstyle.assis`](../std/fluxstyle.assis), testado em
[`tests/test-fluxstyle-06.py`](../tests/test-fluxstyle-06.py). É a terceira etapa do plano
"FluxStyle e SansSCript 1.0: 3D em tempo real": a **aparência** das cenas do HTDL 0.7. O 0.5 diz onde cada objeto está;
o 0.6 diz de que cor ele é, como a luz cai nele e por qual lente a cena é vista. Todo arquivo 0.1 a 0.5 continua válido
e com o mesmo resultado; `fluxstyle 0.6;` implica tudo do 0.5.

```fxs
fluxstyle 0.6;

style scene { scene.background: #0f1724; }
style camera { camera.fov: 40deg; }
style light[kind=directional] { light.color: #fff2dd; light.intensity: 1.2; rotateX: -40deg; }

flow Cubo {
    input sobre: bool = self.hovered;
    choose(sobre, #ff6644, #cc3322) -> material.color;
    0.3 -> material.roughness;
}
bind #cubo to Cubo;
```

Exemplo completo em [`exemplos/0.6/cena.fxs`](../exemplos/0.6/cena.fxs).

## Propriedades novas

Nos blocos `style` elas usam o nome completo (`material.color: #c33;`), porque `color` já é a cor do texto.

| Id | Propriedade | Vale em | Tipo | Domínio | Sem valor |
| --- | --- | --- | --- | --- | --- |
| 39 | `material.color` | `model` | `color` | qualquer | `paint.background`, senão azul-acinzentado `#7c9cbf` |
| 40 | `material.emissive` | `model` | `color` | qualquer | preto (não emite) |
| 41 | `material.roughness` | `model` | `number` | 0 a 1 | 1 (fosco, sem brilho) |
| 42 | `light.color` | `light` | `color` | qualquer | branco |
| 43 | `light.intensity` | `light` | `number` | 0 a 16 | 1 (`ambient`: 0.35) |
| 44 | `light.range` | `light` (`point`, `spot`) | `number`, unidades de cena | 0 a 30000; 0 = sem limite | 0 |
| 45 | `light.angle` | `light` (`spot`) | `number`, graus | 1 a 179 (abertura total do cone) | 45 |
| 46 | `camera.fov` | `camera` (`perspective`) | `number`, graus | 10 a 170 (vertical) | 50 |
| 47 | `camera.near` | `camera` | `number` | > 0 até 30000 | 0.05 |
| 48 | `camera.far` | `camera` | `number` | > 0 até 30000 | 1000 |
| 49 | `camera.active` | `camera` | `bool` | | a primeira câmera é a ativa |
| 50 | `scene.background` | `scene` | `color` | qualquer | `#e9eef2` |

- Sem o cabeçalho 0.6 os nomes novos são `F202`; fora do domínio, `F404`; tipo errado (`1 -> material.color`), `F201`.
- Em outros tipos de nó o navegador ignora a propriedade (como `target.x` fora de uma `scene`): o FS não conhece o
  papel do nó na hora de avaliar, só o seletor.
- Alfa da cor: `material.color` e `scene.background` com alfa menor que 255 são desenhados opacos nesta versão
  (transparência entra junto da ordenação de triângulos, na 1.0). O alfa de `light.color` multiplica a intensidade.
- `camera.active`: a câmera ativa é a primeira com `camera.active` verdadeiro; se nenhuma tiver, a primeira câmera.
  Como `camera.active` pode vir de `state(...)`, a página troca de câmera mudando estado, sem script com geometria.
- `camera.near` maior ou igual a `camera.far` não é erro de FS: o navegador usa `far = near * 2`.
- `directional` e `spot` iluminam na direção do seu `-z` local depois de `rotateX/Y/Z`, como no glTF. Sem giro elas
  vêm de quem olha; `rotateX: -90deg` aponta para baixo.

`Style` guarda 50 propriedades e `commit` aceita 15, 26, 29, 38 ou 50 valores.

## Como o navegador usa

Faces planas (Lambert) com brilho de Blinn-Phong: `roughness` 1 é fosco; perto de 0 o brilho fica menor e mais forte.
A luz é calculada nos vértices de cada face e interpolada, então spot e alcance variam suavemente sobre faces grandes. `emissive` soma à cor final e não depende de luz. Cada luz soma `cor * intensidade * atenuação`; com `range`, a
atenuação vai de 1 a 0 de forma suave até a distância `range`; o cone da `spot` tem borda suave nos últimos 10% do ângulo.
Tudo em inteiros, com o mesmo resultado em toda máquina.

## Próximas etapas

SansSCript 0.5 traz mundos 3D (molas e física dos objetos da cena). A 1.0 traz clique e foco em `model`, scripts do
AssisWeb sobre a cena, recorte por visibilidade, resolução dinâmica e acessibilidade dos modelos.
