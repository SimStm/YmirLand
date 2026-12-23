# Landscape da Unreal

Prepare as alturas e as camadas de material para um Landscape da Unreal. Este caminho é experimental: tem testes locais, mas ainda não foi conferido dentro do Unreal Editor.

## TL;DR

1. Em **Propriedades → Saída**, mude **Destino 3D** para **Unreal Landscape**.
2. Ajuste a largura e a faixa de altitude, aperte `Ctrl+E` e extraia o ZIP inteiro.
3. Na pasta `unreal`, rode `python landscape.py ../LandscapeImport`.
4. No modo Landscape, importe `LandscapeImport/height.r16` com os valores de `unreal/README.md`.

## Exportar para Landscape {#landscape}

![Seleção dos dois formatos em Propriedades](/images/ui/engines.webp)

1. Comece com **Serra**. Selecione a superfície final. Na aba **Saída** de Propriedades, escolha **Unreal Landscape** ou **Unreal + Houdini** em **Destino 3D**. Defina a largura total em metros antes de recortar.
2. Escolha uma faixa de altitude que cubra todos os picos e vales. Com ±2048 m, o passo é de 6,25 cm. Mantenha a faixa nas próximas exportações. Exporte e extraia o ZIP inteiro.
3. Na pasta unreal, execute `python landscape.py ../LandscapeImport`. Na primeira vez, use um destino vazio. No modo Landscape, importe **LandscapeImport/height.r16**. O R16 da raiz usa outra codificação.
4. Consulte **unreal/README.md** para configurar seções, posição, escala e as três camadas de material. Quando mudar o terreno, rode o script de novo para o mesmo destino e reimporte no editor. Faça uma cópia da pintura manual antes. Mudanças de grade ou transformação exigem uma pasta nova.

## Veja também

- [Houdini](houdini.md)
- [Arquivos da exportação](formats.md)
