# FluxStyle (FS)

FluxStyle é a linguagem de apresentação do ecossistema AssisScript: faz o papel
do CSS para documentos [HTDL](https://github.com/Vibe-O-Coder/Hypertext-Div-Language-HTDL-),
só roda no **AssisBrowser** e não carrega as partes de compatibilidade do CSS.
Em vez de cascata por especificidade, cada propriedade de um nó tem um único
produtor, e o estilo é dinâmico por padrão: entradas (estado da página,
espaço disponível, estado do nó) passam por expressões puras e viram layout,
pintura e destinos de movimento, todos confirmados juntos.

```fxs
flow CardVisuals {
    input expanded: bool = state("card.expanded", false);
    input available: length = parent.availableWidth;

    let cardWidth = min(available, choose(expanded, 640px, 320px));

    cardWidth -> layout.width;
    choose(expanded, #7454d8, #252936) -> paint.background;
    choose(expanded, -8px, 0px) -> target.offsetY;
}

bind .card to CardVisuals;
```

O movimento até `target.*` é calculado pelo [SansSCript](https://github.com/Vibe-O-Coder/SansSCript-SSC-).

## FluxStyle 0.2

Com o cabeçalho `fluxstyle 0.2;` o mesmo modelo de flow ganha seletores no `bind` (tipo HTDL,
atributo, `>`, descendente, `:not`...), `token`, `extends`/`override`, herança declarada
(`parent.paint.text`), propriedades novas (margem, mínimos/máximos, borda, `justify`, `wrap`...),
`mix()`, `grid()` e o atalho opcional `style seletor { propriedade: valor; }`. Não há cascata:
seletores só escolhem nós e cada propriedade de um nó continua tendo um único produtor.
Veja [docs/FS-0.2.md](docs/FS-0.2.md) e [exemplos/0.2/cartao.fxs](exemplos/0.2/cartao.fxs).


## FluxStyle 0.3

`fluxstyle 0.3;` acrescenta os destinos `target.scale`, `target.rotate` (com o sufixo `deg`) e
`target.opacity`, que o [SansSCript 0.2](https://github.com/Vibe-O-Coder/SansSCript-SSC-) anima com molas.
Especificação em [docs/FS-0.3.md](docs/FS-0.3.md); exemplo em [`exemplos/0.3`](exemplos/0.3).

## FluxStyle 0.4

`fluxstyle 0.4;` estiliza os componentes próprios do HTDL pelo nome (`style x-produto { ... }`,
`x-produto > heading`) e faz os seletores conhecerem os tipos e atributos do HTDL 0.3 a 0.5.
Especificação em [docs/FS-0.4.md](docs/FS-0.4.md).

## FluxStyle 0.5: 3D

`fluxstyle 0.5;` posiciona, gira e escala objetos das cenas 3D do HTDL 0.7 (`target.x/y/z`,
`target.rotateX/Y/Z`, `target.scaleX/Y/Z`; seletores `scene`, `model`, `camera`, `light`, `[shape]`) e traz
o núcleo inteiro [`std/fluxspace.assis`](std/fluxspace.assis) (seno por tabela, matrizes, perspectiva).
É a primeira etapa do FluxStyle 1.0 com 3D em tempo real. Especificação em [docs/FS-0.5.md](docs/FS-0.5.md).

## FluxStyle 1.0

`fluxstyle 1.0;` congela tudo o que o 0.6 aceita: nada novo, nada removido, e os ids, nomes, domínios e erros não
mudam em nenhuma 1.x. A tabela completa das 50 propriedades está em [docs/FS-1.0.md](docs/FS-1.0.md).

## FluxStyle 0.6: aparência 3D

`fluxstyle 0.6;` dá cor e material aos modelos (`material.color`, `material.emissive`, `material.roughness`), ajusta as
luzes (`light.color`, `light.intensity`, `light.range`, `light.angle`) e as câmeras (`camera.fov`, `camera.near`,
`camera.far`, `camera.active`) e pinta o fundo da cena (`scene.background`). Especificação em [docs/FS-0.6.md](docs/FS-0.6.md).

## Estado

- **Implementação:** [`std/fluxstyle.assis`](std/fluxstyle.assis), em AssisScript.
  Analisa `flow`/`input`/`let`/`bind`, verifica tipos, unidades, dependências e
  produtor único, e avalia um nó de forma transacional. Depende do HTDL.
- **Documentação da biblioteca:** [docs/BIBLIOTECA-fluxstyle.md](docs/BIBLIOTECA-fluxstyle.md).
- **Especificação (rascunho):** [referência do FS](docs/especificacao/10-fluxstyle-referencia.md),
  [FS e fluxo](docs/especificacao/09-fluxstyle-e-fluxo.md),
  [gramáticas FS e SSC](docs/especificacao/16-gramaticas-fs-e-ssc.md) e
  [contrato FS, SSC e AssisScript](docs/especificacao/12-contrato-fs-ssc-e-assisscript.md).
- **Exemplos de rascunho:** [exemplos/rascunho](exemplos/rascunho).

## Como este repositório se relaciona com o AssisScript

Este repositório é a fonte oficial do FluxStyle. O AssisScript continua
distribuindo uma cópia de `std/fluxstyle.assis` na stdlib, sincronizada a
partir daqui. Para usar a versão deste repositório, coloque a raiz dele (e a do
HTDL) no `ASSIS_PATH`, que tem prioridade sobre a stdlib:

```sh
ASSIS_PATH=/caminho/FluxStyle-FS-:/caminho/Hypertext-Div-Language-HTDL- assis run app.assis
```

## Testes

Precisam de checkouts do AssisScript e do HTDL, ao lado deste repositório ou
indicados por `ASSISSCRIPT_ROOT` e `HTDL_ROOT`:

```sh
git clone https://github.com/Vibe-O-Coder/AssisScript ../AssisScript
git clone https://github.com/Vibe-O-Coder/Hypertext-Div-Language-HTDL- ../Hypertext-Div-Language-HTDL-
make -C ../AssisScript -B bin/assis
python3 tests/test-fluxstyle.py
python3 tests/test-fluxstyle-02.py
```

A CI usa o HTDL da `main`.

## Licença

CC BY-NC-SA 4.0, a mesma do AssisScript.
