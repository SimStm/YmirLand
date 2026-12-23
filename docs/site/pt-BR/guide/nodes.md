# Terrenos com nodes

Cada node produz altura, máscara ou textura. O **node selecionado** comanda as vistas e abre em **Propriedades**. O node com a bandeira é a **saída final**, que a exportação grava; [mude-a](#quick) pelo menu do botão direito. Use o slider para explorar e digite um valor para repetir um ajuste.

![Terraços e cristas ligados ao node Misturar](/images/ui/nodes.png)

## 1. Comparar erosão na mesma serra {#first}

1. Abra um projeto novo. Use a semente 42, altitude máxima 1600, rugosidade 60 e resolução 513.
2. Clique em **Cristas** e gire a câmera para ver o perfil. Selecione **Térmica** e aumente a erosão de 4 para 20. Os cumes íngremes cedem material para as encostas.
3. Alterne entre os dois nodes. A primeira saída preserva o original. Volte a Térmica e restaure 4.

## 2. Misturar terraços e cristas {#mix}

1. Com **Térmica** selecionado, procure **Terraços** na Biblioteca e clique para inserir. Use 8 para dividir a altitude em dez intervalos.
2. Adicione **Misturar**. Arraste da saída de Terraços até **A** e de Cristas até **B**. Também dá para escolher as fontes nas listas de Propriedades.
3. Experimente o peso de B em 0, 50 e 100. Você verá os degraus, a média e as cristas originais. Uma saída pode alimentar várias entradas. O editor recusa ciclos e tipos incompatíveis.
4. Arraste os blocos para organizar. Clique com o botão direito para duplicar ou desconectar. Dois cliques em uma ligação de altura inserem um filtro térmico. Ctrl+Z desfaz a edição.

## 3. Aplicar uma textura só nos cumes {#branches}

1. Selecione Cristas, adicione **Por altitude** e ajuste o limiar em 65. Veja em 2D onde a máscara fica branca.
2. Insira **Textura** e importe um PNG ou JPEG em Propriedades. Para trazer sua própria máscara use **Máscara de arquivo**.
3. Adicione **Superfície**. Ligue Cristas em A, Textura em B e Por altitude em Máscara. Com intensidade máxima, a imagem aparece nas áreas brancas. **Negar máscara** troca cumes por vales.
4. Para trabalhar com dados reais, importe uma região no mapa e envie ao grafo. Isso substitui o grafo atual por relevo, imagem e superfície. Salve antes para manter as duas versões. Guarde o ZIP geográfico com os créditos e vetores.

## 4. Desenhar uma estrada {#draw}

1. Adicione **Traçado** e desenhe em 2D. Arraste os pontos para ajustar as curvas.
2. Ligue Cristas em A de **Estrada** e Traçado em Máscara. Examine em 3D a faixa nivelada. A inclinação segue um plano ajustado ao caminho.
3. Para esculpir à mão, conecte **Pintar relevo** às cristas e desenhe em 2D. Ajuste a largura do pincel. Intensidade acima de 50 eleva, abaixo de 50 escava. Cada node guarda um traço. Encadeie outro para preservar o anterior.

## 5. Escolher qualidade e exportar {#help}

- **Resolução** define o terreno calculado. **Qualidade na tela**, em **Exibição** na vista, controla a malha exibida, de 65 a 4097 amostras por lado, limitada pela resolução. Comece com 129 e aumente para 513 ao inspecionar uma estrada. Experimente luz, sombras e malha de arame.
- O limite é de 64 nodes e 8193 amostras por lado ([terrenos grandes](#large-terrains)). A prévia inicial simplificada pode mudar ao terminar o cálculo.
- Ctrl+S salva o projeto. Confira se a bandeira está na saída que você quer e use Ctrl+E para exportar um ZIP. Uma saída de altura inclui relevo e materiais. Uma máscara ou textura exporta o raster correspondente. O perfil de rascunho calcula em 257. O recorte regional de altura mantém a densidade original.

## 6. Erodir uma encosta com chuva {#rain}

![Erosão hidráulica com chuva e evaporação](/images/ui/hydroYL.png)

1. Ligue **Montanha** à entrada A de **Erosão hidráulica**. Use 12 passos, chuva 50 e evaporação 4%. Compare com 24 passos. O solo é removido onde a água ganha movimento e parte do material volta a se depositar.
2. Para criar uma nascente, ligue **Pincel** em Máscara. Aqui a máscara controla onde chove. A água pode atravessar a borda pintada. As bordas do terreno são fechadas.
3. Ligue **Vazão acumulada** e **Sedimento suspenso** à montanha original em ramos separados. Repita os parâmetros e a máscara. Use **Inundação** para ver a superfície da água. A máscara de profundidade satura a 12% da amplitude vertical.
4. Em **Competição de espécies**, varie umidade e nível do mar. A semente controla a distribuição inicial. A saída é uma textura. **Colonização vegetal** produz uma máscara de cobertura. Os passos são unidades do modelo, sem equivalência com tempo físico.

## 7. Reutilizar uma fórmula {#variables}

Em **Variáveis e resolução**, digite base = roughness / 2. Em **Fórmula da intensidade**, use base + 5. Com rugosidade 60, o resultado é 35. Apague a fórmula para recuperar o slider. Use uma definição por linha, ponto decimal e operadores +, -, * e /. Os nomes seed, relief e roughness são reservados.

Escolha 129 × 129 no node de erosão e 513 × 513 no terreno. O filtro recebe uma grade reduzida e a saída volta à grade do projeto por interpolação bilinear. Reavalie na resolução final porque a escala dos detalhes e do transporte muda.

## 8. Importar e exportar malhas {#meshes}

1. Arraste um OBJ ao grafo ou escolha **Modelo OBJ** e abra o arquivo em Propriedades. Escolha o eixo vertical Y ou Z e a unidade. Use triângulos ou polígonos convexos. O limite de entrada pela interface é 5 MB, 100 mil vértices e 120 mil triângulos.
2. A projeção usa a face mais alta em cada ponto. Cavernas, paredes verticais e materiais do OBJ não são preservados. A maior dimensão horizontal ocupa o quadrado do terreno. Para manter a escala, informe essa largura em metros no painel de exportação.
3. Selecione uma saída de altura. Em **Erro alvo da malha**, escolha 5 m e use Ctrl+E. A grade uniforme usa até 129 amostras por eixo. O modo adaptativo adiciona linhas e colunas até a meta ou o limite de 200 por eixo.
4. Extraia terrain.obj ou terrain.usda do ZIP. Ambos usam Y para cima, metros e coordenadas UV. O campo mesh.max_error_m em manifest.json mede o maior desvio vertical nas amostras do terreno. Se target_met for falso, confira o aviso e use height.npy para preservar a grade exportada.

## 9. Organizar a montanha e repetir filtros {#stack}

![Pilha de filtros com dois passos](/images/ui/stackYL.png)

1. Selecione Montanha e digite Fjord/Serra no campo **Grupo / subgrupo**. Abra Grupos no Explorador para selecionar os membros. Retire o texto para remover um membro sem apagar o node.
2. Adicione **Portal**, nomeie a saída e clique em **Criar receptor**. Mude o grupo do receptor para Fjord/Litoral. **Ir à origem** volta ao emissor. A ligação transporta altura e continua válida ao renomear a origem.
3. No receptor, adicione **Pilha de filtros**. Use as setas para trocar Terraços e Suavizar. Suavizar por último arredonda os degraus. Terraços por último recria bordas nítidas.
4. Cada caixa ativa uma etapa. O controle **Repetições** executa a sequência inteira de zero a doze vezes. Zero devolve a entrada original. A intensidade geral e a máscara controlam a mistura do resultado final. Use até doze filtros por pilha.

## 10. Transferir uma crista e pintar altitudes {#colors}

![Paleta com amostras editáveis](/images/ui/swatchYL.png)

1. Em **Transpor relevo**, conecte o terreno de destino em A e a montanha de origem em B. Origem X e Y selecionam o centro da área em B. Destino X e Y posicionam o recorte em A. As posições e o raio são percentuais da grade.
2. A transferência subtrai um plano calculado na borda da origem. Aumente a suavização para integrar a crista à encosta. A máscara controla a influência no destino.
3. Adicione **Paleta linear**. Escolha uma das quatro paletas, clique nas cores para alterá-las e use Inverter ordem para trocar vales e cumes. Com intensidade 50, as cores são espaçadas igualmente por altitude e interpoladas em luz linear. Conecte a saída em B de Superfície e a altura em A.

## 11. Comparar e restaurar versões {#history}

1. Salve o projeto, altere um node e salve novamente. Abra **Histórico → Versões**. Cada salvamento com alterações preserva o documento anterior em .ymirland-history dentro do projeto.
2. Escolha a data para comparar a semente e os nodes por posição. **Restaurar no editor** recupera grafo, terreno e notas. Ctrl+Z desfaz a recuperação. Só Ctrl+S grava essa escolha no projeto.
3. Ao mover o projeto, leve a pasta inteira. As versões incluem imagens incorporadas, mas os arquivos externos continuam sendo referências. O histórico ocupa espaço em disco e não tem limpeza automática.

## 12. Enfileirar exportações {#queue}

1. Em **Histórico → Exportações**, clique em **Salvar e adicionar à fila**. Mude o node selecionado ou o perfil e adicione outra tarefa. Cada entrada guarda uma cópia do documento e as opções daquele momento.
2. Remova uma entrada pendente com ×. Clique em **Executar fila** e mantenha o editor aberto. As tarefas são executadas em ordem e a fila para no primeiro erro. A entrada com falha fica disponível para repetir ou cancelar. Para alterar seus parâmetros, cancele e adicione uma nova cópia.
3. Abra o JSON de uma exportação para consultar o tempo, as opções e o diagnóstico. Em caso de falha, verifique a etapa e a mensagem. A memória indicada nos relatórios bem-sucedidos corresponde às matrizes retidas pelo grafo.

## 13. Exportar para Landscape {#landscape}

![Seleção dos dois formatos em Propriedades](/images/ui/engines.png)

1. Comece com **Serra**. Selecione a superfície final. Na aba **Saída** de Propriedades, escolha **Unreal Landscape** ou **Unreal + Houdini** em **Destino 3D**. Defina a largura total em metros antes de recortar.
2. Escolha uma faixa de altitude que cubra todos os picos e vales. Com ±2048 m, o passo é de 6,25 cm. Mantenha a faixa nas próximas exportações. Exporte e extraia o ZIP inteiro.
3. Na pasta unreal, execute `python landscape.py ../LandscapeImport`. Na primeira vez, use um destino vazio. No modo Landscape, importe **LandscapeImport/height.r16**. O R16 da raiz usa outra codificação.
4. Consulte **unreal/README.md** para configurar seções, posição, escala e as três camadas de material. Quando mudar o terreno, rode o script de novo para o mesmo destino e reimporte no editor. Faça uma cópia da pintura manual antes. Mudanças de grade ou transformação exigem uma pasta nova.

## 14. Trazer uma máscara pintada no Houdini {#houdini}

1. Exporte para **Houdini** ou para os dois destinos. Extraia todo o ZIP. Mantenha **height.npy** ao lado da pasta houdini.
2. Defina YML_BUNDLE com o caminho da extração e cole o exemplo de **houdini/README.md** em um Python SOP vazio. Use **create** para criar quatro volumes. Para atualizar um heightfield alinhado, use **update** com a mesma resolução e espaçamento. Recalcule o SOP quando substituir os arquivos.
3. Pinte uma máscara sobre um pico reconhecível. Execute o exemplo **write_mask** no console Python do Houdini. No YmirLand, adicione o node de máscara de arquivo, carregue o novo PNG e conecte a uma entrada de máscara. Confira a posição do pico antes de misturar. A transferência usa 8 bits.

Os dois fluxos são experimentais. Os adaptadores têm testes locais. A validação nos editores nativos está pendente.

## 15. Criar uma ilha polar {#polar}

![Terreno polar e os dois ramos do grafo](/images/ui/polarPreset.png)

1. Salve o grafo atual antes de escolher **Polar** na biblioteca. A montanha alimenta **Geleira e mar** para a altura e **Paleta polar** para a cor. Selecione a superfície final para ver o conjunto.
2. Selecione a geleira. Baixe a linha de neve para aumentar o acúmulo. Zere **Gelo marinho** para isolar as placas que se desprendem da geleira. Se o gelo terminar acima da costa, suba o nível do mar ou baixe a linha de neve. Uma máscara limita a formação de gelo. As placas podem sair da área mascarada.
3. Aumente os passos e a deriva. Compare uma corrente de 0° (leste) com 90° (sul). Clique em **Copiar ajustes para saídas polares** para alinhar os nodes que usam as mesmas entradas de relevo e máscara. A cópia vale para os valores atuais dos controles. Selecione a superfície novamente.
4. Adicione **Placas de gelo** e conecte a montanha original à entrada A. Copie os ajustes da geleira de novo. Selecione a nova máscara para exportar ou use-a para misturar duas texturas.

A simulação usa até 257 × 257 células. Resoluções maiores interpolam o resultado. As placas rígidas podem ficar presas umas nas outras ou na costa. Cada passo é um controle artístico sem duração fixa.

## 16. Comparar a memória das exportações {#build-memory}

1. Abra a aba **Saída** em Propriedades. O **Pico estimado** inclui o grafo ativo, o processo de exportação e a montagem do pacote. Experimente o rascunho, uma área menor ou outro destino 3D. O recorte ainda avalia a grade de origem inteira.
2. Adicione uma tarefa à fila. A previsão acompanha os ajustes salvos. Execute a tarefa e abra **Histórico → Exportações** para comparar a estimativa em azul com a medição em verde. As duas barras usam a mesma escala dentro de cada relatório.
3. Baixe o JSON para consultar os valores em bytes. Quando error_percent é negativo, o consumo superou a previsão. **Grafo retido** indica as matrizes mantidas após a avaliação. O pico do processo inclui também matrizes temporárias e a geração da malha.

![Picos de memória em três relatórios de exportação](/images/ui/finished.png)

A previsão é aproximada. Reserve memória para o navegador, o servidor, a GPU e os demais programas. A medição cobre um processo novo por exportação. Relatórios antigos e algumas plataformas podem ficar sem medição.

## 17. Conectar vários Terrains na Unity {#unity-grid}

![Configuração de blocos para Unity](/images/ui/unityTiles.png)

1. Selecione uma saída de altura ou superfície. Use 513 amostras e largura de 2000 m. Em **Blocos Unity**, escolha **4 × 4** com a área inteira. Exporte e extraia o ZIP. Cada um dos 16 blocos cobre 500 m com 129 amostras por lado. A última amostra de cada bloco é compartilhada com o vizinho.
2. Instale o importador uma vez pelo Package Manager da Unity. Escolha **Install package from disk** e abra **unity/Package/package.json**. Mantenha a pasta do pacote em um local estável fora de Assets.
3. Na cena de destino, abra **Tools → YmirLand → Import Terrain Grid** e selecione **unity/terrain.json**. Salve a cena. Mova o objeto raiz para reposicionar o conjunto. Mantenha a escala em um.
4. Confira o componente TerrainGrid. **Reconnect Terrains** refaz as conexões. Uma nova importação cria outra pasta de assets e outra grade. Desfazer remove os objetos da cena e preserva os assets.

![Grade conectada após reabrir a cena na Unity](/images/ui/unityGrid.png)

![Mesmos blocos afastados para inspeção](/images/ui/unitySplit.png)

A segunda imagem afasta os blocos temporariamente para inspeção. A altura e a cor coincidem nas bordas. Cada Terrain recebe um collider e uma camada de cor pré-calculada. Recortes fora das dimensões padrão podem passar por reamostragem. Aumentar o número de blocos divide o detalhe existente. A grade de origem ainda tem limite de 2049 amostras por eixo.

## 18. Refinar a grade da Unity {#refinement}

![Resolução e detalhe procedural por bloco](/images/ui/refinedTiles.png)

1. Comece com uma grade de 513 amostras e escolha **4 × 4** blocos. Defina **Amostras por bloco** como 1025. As bordas compartilhadas resultam em 4097 amostras por eixo. Em um terreno de 2000 m, o espaçamento fica em cerca de 0,49 m.
2. Deixe **Detalhe procedural** em zero para interpolar os dados de elevação. Para criar cristas sintéticas nas encostas, experimente 42. O controle aparece quando a saída tem pelo menos o dobro dos intervalos da origem. Mantenha a semente para reproduzir o resultado. Para um DEM medido, mantenha o detalhe em zero.
3. Exporte e importe como na seção anterior. O grafo de base, a malha genérica e os pacotes dos outros motores mantêm suas próprias resoluções. As texturas da Unity usam cores interpoladas.

![4097 amostras distribuídas por 16 Terrains na Unity](/images/ui/refinedUnity.png)

O exportador grava um bloco por vez. O tamanho sem compressão considera apenas altura e RGB. Reserve memória e disco extras para carregar todos os Terrains na Unity. A maior grade selecionável tem 32769 amostras por eixo. Comece com uma grade pequena para conferir o projeto de destino.

## 19. Reutilizar um ramo como extensão {#extensions}

1. Salve o projeto antes de testar o preset Serra. Selecione a montanha e abra **Biblioteca → Extensões → Exemplo**. Em Fjord Strata, escolha a montanha como entrada de altura, ajuste Terraços e clique em **Inserir nodes**. Aparecem quatro nodes conectados em um grupo próprio.
2. Selecione a nova superfície e abra **Criar da seleção**. Dê o nome Nordlys e clique em **Criar e instalar**. A montanha externa vira uma entrada. Escolha outra altura para aplicar a mesma receita a um ramo diferente.
3. Use o ícone de download para guardar uma cópia em JSON. Em outra máquina, carregue com **Abrir JSON**. O editor verifica a compatibilidade com a API v1 e os tipos das portas. É possível guardar até 16 painéis localmente neste navegador.

![Controles gerados para a extensão](/images/ui/extensionAuthor.png)

Desmarque **Painel ativo** para ocultar os controles. A lixeira remove a receita instalada. Os nodes inseridos continuam editáveis e o projeto pode ser reaberto sem a extensão. Alterações nos sliders valem para a próxima inserção.

## 20. Retomar a erosão hidráulica {#checkpoints}

1. Ligue a saída de altura de **Montanha** à entrada de **Erosão hidráulica**. Selecione o node de erosão e use 12 passos e chuva 50. Clique em **Guardar etapa** e salve o projeto.
2. Reabra o projeto. A prévia mostra o relevo ao fim dos 12 passos. Mude a chuva para zero e aumente a evaporação. Clique em **Continuar** para ver o que acontece com a água e os sedimentos que ficaram na superfície.

![Etapa guardada após 12 passos](/images/ui/erosionSaved.png)

3. Em **12 + 12**, o primeiro número indica passos guardados e o segundo, passos em edição. **Voltar à etapa** descarta a prévia. **Guardar etapa** incorpora a nova etapa. **Reiniciar** apaga o histórico do node e simula a partir da entrada com os ajustes atuais.

![Continuação com mais 12 passos](/images/ui/erosionResume.png)

A técnica também funciona com sedimento, inundação, profundidade, escoamento, canais e pigmento. Cada node guarda até 12 etapas ou 240 passos. O projeto aceita 480 passos guardados. O cache local acelera a retomada. Se a entrada, a máscara, a textura ou a resolução mudar, o programa repete as etapas na nova grade. A exportação também recalcula as etapas. Salve o projeto para levar o histórico para outra máquina.

## 21. Inspecionar o terreno em 8K {#photo}

1. Na vista 3D, enquadre o terreno e ajuste a luz. **Foto** salva a vista da janela. Para uma imagem quadrada, clique em **2K – 8K**. O giro da câmera para ao abrir a prévia.
2. Escolha **8K** e acompanhe os 64 blocos. Se a memória estiver baixa, clique em **Cancelar** ou escolha **2K**. A imagem RGBA de 8192 × 8192 ocupa 256 MiB antes da compressão. O navegador usa memória adicional para a cena, a exibição e o PNG.

![Prévia em 8K](/images/ui/photo8k.png)

3. Clique em **1:1** e use as barras de rolagem para examinar uma encosta. **Ajustar** mostra a imagem inteira. **Salvar PNG** mantém a transparência ao redor do terreno e inclui os créditos na base quando há dados geográficos atribuídos.

![Inspeção em escala real](/images/ui/photoDetail.png)

A resolução da foto controla os pixels da imagem. Para aumentar o detalhe geométrico, ajuste também a resolução do terreno e a malha de prévia antes de abrir a foto. No teste local com o preset Serra, a soma da memória residente dos processos do navegador passou de 909 MiB antes do teste para um pico observado de 2024 MiB durante a etapa de 8K. Essa soma pode contar memória compartilhada mais de uma vez e não mede a memória dedicada da GPU.

## 22. Modelar um penhasco com saliência {#cliff}

1. Salve o projeto antes de escolher **Penhasco · 2.7D** na biblioteca. O preset substitui o grafo. A altura de **Chapada** entra em A de **Superfície** e a textura entra em B.
2. Selecione **Superfície**. Em **Avanço**, experimente 16%. Para um terreno de 2.000 m, o topo avança até 320 m. A direção parte do norte em 0° e passa pelo leste em 90°. Uma máscara opcional limita tanto o deslocamento quanto a mistura de cores.

![Penhasco e conexões](/images/ui/cliff.png)

3. Clique em **Perfil** na vista 3D. Aumente a altura da borda para deslocar só o topo. Reduza a transição para concentrar a dobra. Verifique se há cruzamentos na malha. Para desativar o efeito, zere o avanço.

![Silhueta da saliência](/images/ui/cliffSide.png)

Exporte com **Superfície** selecionada. O ZIP inclui a grade completa em `terrain-full.ply` com UVs, a malha simplificada em OBJ e USD e os pontos em XYZ. Confira `mesh.target_met` em `manifest.json` antes de usar a malha adaptativa. O deslocamento é aplicado na saída 3D. Os mapas de altura, as normais de relevo e os Terrains nativos da Unity mantêm o relevo sem avanço. Para representar a saliência na Unity, importe o OBJ como malha.

## 23. Compartilhar uma coleção de terrenos {#library}

1. Na **Biblioteca**, escolha o preset Penhasco e ajuste o node Superfície. Abra **Meus terrenos**, digite Jotunheim e clique em **Guardar terreno atual**. A coleção é local e independe do projeto aberto.
2. Use **JSON** para baixar todos os presets. O arquivo inclui grafo, parâmetros, máscaras e modelos incorporados, histórico das simulações e créditos. Revise o conteúdo antes de compartilhá-lo. A coleção aceita 32 presets e até 24 MiB.

![Coleção local de terrenos](/images/ui/library.png)

3. Em outra instalação, escolha **Importar** e abra o JSON. Se algum nome já existir, a importação inteira será recusada. Use **Atualizar** caso a coleção tenha sido alterada em outra janela.
4. Busque Jotunheim e escolha **Aplicar ao projeto**. O grafo e os parâmetros mudam juntos. As notas continuam no projeto atual. Use **Desfazer** para voltar. Remover um preset da biblioteca não altera os terrenos já aplicados.

![Penhasco recuperado da coleção](/images/ui/libraryApplied.png)

A exportação Houdini inclui um utilitário Python para processar presets em segundo plano. O arquivo de preset representa o terreno inteiro, mesmo quando o pacote exporta um recorte. Consulte o README da pasta houdini para iniciar, consultar ou cancelar um processamento e carregar as camadas no compositor.

## 24. Conectar regiões exportadas separadamente {#world}

1. Selecione **Cristas** ou **Ruído** no grafo. No painel de propriedades, abra **Terreno** e ative **Grade de mundo**. Digite a coluna, a linha e a largura em metros. Pressione Enter para confirmar cada campo. Os índices representam regiões procedurais. Para coordenadas geográficas use **Mapa real**.
2. Exporte a região inteira para Unity com uma grade 2 × 2. Use a seta para a direita para ir uma coluna a leste e exporte de novo. Mantenha os mesmos parâmetros, semente, largura, resolução e refinamento. Cada região terá quatro Terrains.

![Coordenadas de mundo no editor](/images/ui/world.png)

3. Instale o pacote da seção 17 uma vez e importe cada `unity/terrain.json`. As raízes começam sobrepostas. Na Hierarchy, selecione as raízes, deixando por último a que deve ficar parada. Use **Tools → YmirLand → Join Selected World Cells**. Salve a cena. Para acrescentar uma região, selecione também as raízes já conectadas.

![Três regiões com 12 Terrains na Unity](/images/ui/worldUnity.png)

O importador confere as bordas antes de mover os terrenos. Uma linha a sul corresponde ao eixo Z negativo da Unity. A posição é calculada pela diferença entre índices inteiros. Mantenha a região carregada perto da origem local. Não há carregamento automático de regiões distantes. Se um filtro ou erosão alterar as bordas, exporte todo o relevo de uma vez com vários blocos.

## 25. Ilumine a grade completa e pinte a erosão {#lighting}

Escolha **Material aluvial** na biblioteca. Selecione a superfície e, em **Exibição**, reduza a qualidade na tela para 129. Alterne a iluminação da grade completa para comparar a mesma geometria. Ajuste a oclusão do céu para destacar ravinas. A iluminação preserva as alturas. Superfícies com saliências usam a iluminação da malha.

![Normais da grade completa e oclusão do céu](/images/ui/lightGrid.png)

1. Siga a conexão da montanha até a erosão hidráulica. Os dois mapas de erosão recebem a mesma altura **original**. Mantenha chuva, evaporação, intensidade e iterações iguais às da erosão.
2. Selecione um mapa de erosão. O fluxo acumula a água que sai de cada célula. O desgaste soma o material removido e os depósitos somam o material devolvido ao solo. O sedimento suspenso é o que sobra na água no fim. Cada máscara é normalizada separadamente. O fluxo usa compressão logarítmica.
3. Ligue a altura erodida à entrada A de Material aluvial, o fluxo a B e os depósitos à máscara opcional. Encostas íngremes expõem rocha. A intensidade controla o escurecimento por umidade e a areia depositada. Experimente desconectar os depósitos.
4. Ligue a mesma altura erodida e o material à Superfície. Exporte uma grade de 4 × 4 para a Unity. Cada bloco recebe a cor base. O importador ainda não aplica os mapas separados de normais e oclusão automaticamente. A luz da cena influencia o resultado.

![Grafo aluvial](/images/ui/alluvial.png)

![Grade na Unity depois de reabrir a cena](/images/ui/alluvialUnity.png)

### Escave vales largos

Selecione a erosão hidráulica. Ajuste **Erosão em escala ampla** para 85. A primeira simulação usa um quarto da resolução por eixo e soma apenas a mudança de altura antes da simulação em resolução completa. Zero mantém a etapa única original. Clique em **Sincronizar erosão e mapas** para copiar os ajustes, a resolução e a expressão de intensidade para os ramos que recebem a mesma altura e máscara de chuva. Ramos com etapas salvas ficam de fora. Selecione Superfície novamente para ver o material.

![Controle de escala ampla e sincronização](/images/ui/hydroSync.png)

## 26. Ajuste a prévia à distância da câmera {#distance}

1. Escolha Serra, ajuste a malha para 513 × 513 e ative **Detalhe por distância**, os dois em **Exibição** na vista.
2. Aproxime a câmera do pico. O contador mostra o número de triângulos e a porcentagem da malha completa. O editor mantém mais triângulos perto de encostas irregulares do que em áreas planas.
3. Reduza a tolerância em pixels para preservar detalhes pequenos. Aumente para simplificar mais. A estimativa usa a distância da câmera e o erro de altura. Os blocos preservam as bordas compartilhadas.

![Malha distante](/images/ui/lodFar.png)

![Malha de perto](/images/ui/lodNear.png)

O controle começa desligado e afeta apenas a prévia. Saliências mantêm a malha fixa. A foto rápida captura a vista atual e as fotos de 2K a 8K usam toda a malha selecionada. A exportação usa as configurações de geração do terreno.

## 27. Leve construções do mapa para a Unity {#city}

1. Abra **Mapa real**, escolha uma região pequena e ative **Vetores OSM** antes de importar. Cada lado deve ter no máximo 0,1 grau. Use **Sobrepor vetores** para conferir a imagem. Azul indica construções e água, dourado indica vias e verde marca uso do solo e árvores.
2. Salve **city.json** ou extraia o arquivo do ZIP geográfico junto com o **osm.json**. Se o Overpass estiver indisponível, o download das imagens ainda funciona.
3. Use a região como nodes. Mantenha a Superfície original selecionada. Exporte uma grade para a Unity sem recorte. Os arquivos recebem o mesmo identificador de mapa.
4. Instale o pacote e importe a grade. Selecione a raiz, escolha **Tools → YmirLand → Import City Buildings** e abra **city.json**. Salve e reabra a cena. Projetos antigos sem identificador de mapa precisam de nova extração.

![Mapa de teste local com 44 construções](/images/ui/city.png)

O teste da Unity acrescenta uma 45ª construção com pátio. Os telhados são planos. O importador usa o vértice mais baixo do contorno sobre o terreno e respeita a altura mínima das partes elevadas. As partes substituem o contorno geral. Se faltarem partes, podem aparecer lacunas. Água e uso do solo estão disponíveis apenas no arquivo de dados.

![Teste de volumetria na Unity com pátio aberto](/images/ui/cityUnity.png)

Este comando solicita dados reais. Preserve os créditos das fontes e a atribuição ao OpenStreetMap em city.json.

```sh
python -m ymirland extract-area --south -23.56 --west -46.64 --north -23.54 --east -46.62 --vectors
```

### Vias de superfície

Selecione novamente a raiz da grade e escolha **Tools → YmirLand → Import Road Splines**. Abra o mesmo city.json. O pacote usa Unity Splines 2.9.2. Cada trecho tem uma spline editável e uma malha estática de pavimento. Entre os pontos do OSM a rua segue uma curva Catmull-Rom centrípeta que passa por todos os pontos, então uma curva desenhada com poucos pontos sai redonda e os cruzamentos continuam ligados. Viradas acima de 50° continuam como esquinas. Editar os pontos não reconstrói o pavimento. Pontes e túneis ficam de fora. A importação limita o erro visual do terreno a 1 pixel e eleva o piso em 20 a 29 cm. Os cruzamentos têm sobreposição de malhas e ainda não têm regras de trânsito.

![Rede viária sintética na Unity](/images/ui/roadsUnity.png)

### Arcade Road Builder

Se o asset Arcade Road Builder estiver no projeto da Unity, **Import Road Splines** monta a rede de ruas dele: cruzamentos de verdade, faixas de pedestre, pistas, pontes e o terreno cortado e aterrado para receber as ruas. É um produto separado e não faz parte do YmirLand; sem ele, valem as ruas descritas acima. Não é preciso configurar nada.

1. Importe o terreno.
2. Importe as ruas. A rede cobre só a grade selecionada e leva os créditos do mapa.
3. Importe prédios e árvores, que então se apoiam no chão já moldado. Se vierem antes das ruas, ficam na altura antiga e o Console avisa.

Desfazer remove a rede e devolve o relevo. Para importar de novo sem desfazer, apague primeiro as ruas da rede e depois a rede. Túneis de rua também são montados e abrem buracos no terreno; desfazer os fecha. Duas opções em **Tools → YmirLand**, válidas até fechar o Editor: **Use Arcade Road Builder** (ligada) volta às ruas do YmirLand quando desligada, e **Footways in Arcade Road Builder** (ligada) também monta calçadões, trilhas e escadas; a calçada que só acompanha uma rua fica de fora.

### Materiais das vias

Coloque a pasta textures ao lado de city.json antes de importar as vias. Use road_asphalt_new para asfalto e pisos sem classificação, road_gravel para brita, road_rural_dirt para terra e road_cobblestone para paralelepípedos. Cada pasta aceita albedo.png, normal.png, ao.png e metallic_smoothness.png. O último mapa guarda metalicidade no canal vermelho e suavidade no alfa. A cor se repete a cada quatro metros. Sem albedo o importador usa uma cor sólida.

### Plante árvores do AskrGarden

1. Exporte uma árvore em FBX pelo AskrGarden e arraste o arquivo para Assets na Unity. O pacote de exemplo inclui Vegetation/english_oak.fbx e Vegetation/scots_pine.fbx.
2. Selecione a raiz da grade importada. Abra **Tools → YmirLand → Import Vegetation** e atribua o FBX ou um prefab ao campo **Fallback model**. Se quiser, atribua um modelo por classe em **Broadleaved** (folhosas), **Needleleaved** (coníferas) e **Palm** (palmeiras).
3. Clique em **Choose city.json and plant** e selecione o arquivo da região. Salve a cena. Cada árvore mantém o vínculo com o modelo original.

Cada árvore usa o modelo da sua classe de folha. A classe vem do gênero ou da espécie no OSM, como Pinus, Picea ou Syagrus, ou então de leaf_type. Árvores sem classe conhecida, ou de uma classe sem modelo atribuído, usam o modelo padrão (fallback). Sem ele, essas árvores ficam de fora e o Console informa quantas. Fileiras de árvores (natural=tree_row) viram uma árvore a cada 8 m. As árvores geradas na mata seguem o leaf_type dela: mata mista alterna as duas classes, e as coníferas ficam com 10 a 18 m. Na ausência de altura, o importador usa 7 m. Uma segunda importação cria outro grupo. Desfaça a primeira para substituí-la. Para preencher áreas de mata, ative **Vetores OSM** e escolha **Espaçamento na floresta** antes de importar. Experimente 12 m. Reduza o espaçamento para aumentar a densidade. Deixe desativado para manter apenas os pontos mapeados.

Os pontos verde-água indicam árvores geradas em polígonos de floresta e mata. A grade inclui deslocamentos aleatórios e se repete com o mesmo recorte e ajustes. As alturas de 6 a 12 m são estimativas. O plantio evita construções, vias, água, vazios internos e a proximidade de árvores mapeadas. O limite é de 500 árvores adicionais por extração. Se aparecer o aviso de limite, escolha uma região menor.

![Plantio em uma cena sintética da Unity](/images/ui/forestUnity.png)

![AskrGarden · Unity](/images/ui/oakUnity.png)

### Fachadas modulares

1. Extraia o exemplo e copie YmirLandKit para Assets. Preserve as sete pastas de estilos.
2. Selecione a raiz da grade e use **Tools → YmirLand → Import Modular Buildings** no lugar do comando de volumetria. Abra city.json.
3. Inspecione os filhos de uma construção. Cada malha agrupa módulos com o mesmo acabamento. Uma nova importação cria um grupo separado.

O uso do prédio e o número de andares definem o estilo. Edifícios residenciais a partir de sete andares usam a torre. Quando faltam andares, o importador estima a quantidade pela altura. Prédios genéricos sem altura nem andares (comuns em contornos traçados de imagens) recebem andares pela área: um abaixo de 150 m², dois abaixo de 400 m², três abaixo de 1.200 m² e quatro acima disso; casas vão até dois. Os módulos acompanham as bordas e os pátios. Em prédios sem pátio cujo contorno ocupa pelo menos 85% do retângulo girado que o envolve, telhados de uma, duas ou quatro águas cobrem esse retângulo dentro da altura total. Pequenos recortes e saliências ficam sob o beiral. Contornos ortogonais em L, T e U são divididos em até quatro retângulos (lados de 3 m ou mais), cada um com o próprio telhado. O telhado de cada ala entra no telhado em que encosta, então os dois se encontram em rincões, sem um vão entre eles. A cobertura ocupa até 40% da altura da construção. Outros contornos mantêm telhados planos. Novas extrações priorizam uma fachada externa voltada para uma via de superfície a até 100 m. Sem via adequada, vale a maior borda externa. Essa estimativa não garante acesso para pedestres. Para cidades densas ficarem leves, as molduras e os peitoris das janelas aparecem nos três andares mais próximos da rua. Os andares de cima e as paredes a menos de 3 m de um vizinho usam uma janela mais simples, e a parede encostada em um vizinho não tem janelas até a altura do telhado dele. Ative **Tools → YmirLand → Full Facade Detail** antes de importar para manter as molduras em toda parte. Cada prédio tem dois níveis de detalhe: a partir de uns 150 m, a fachada dá lugar ao volume simples com as janelas desenhadas nas paredes, inclusive as acesas. Aumente o LOD Bias nas configurações de Quality do projeto para a troca acontecer mais longe.

![Unity · YmirLandKit](/images/ui/modularOffice.png)

![Unity · YmirLand](/images/ui/roofDetail.png)

### Materiais das construções

Mantenha a pasta textures ao lado de city.json ao extrair o exemplo. Cada acabamento usa a pasta correspondente, como facade_brick_red, window_glass ou roof_tiles_clay. O importador lê albedo.png como cor, normal.png como mapa de normais e ao.png e metallic_smoothness.png como dados lineares. Sem albedo, mantém a cor sólida. Telhados planos repetem o cascalho a cada quatro metros. O vidro das janelas é transparente e brilhante (Standard da pipeline padrão e URP Lit). Cada abertura envidraçada atravessa a parede. Um fundo escuro (window_interior) fica 5 cm atrás do vidro, logo fora do volume do prédio, então nem o vidro nem as janelas acesas mostram a parede. As portas continuam opacas. building:material e roof:material escolhem o acabamento da fachada e do telhado (tijolo, concreto, vidro, metal ou reboco; telha, metal ou ardósia), e building:colour e roof:colour tingem reboco, concreto, metal e telhados. Prédios com o mesmo acabamento e cor parecida dividem um único material. Tools > YmirLand > Lit Windows (Night) acende cerca de um terço dos interiores das janelas com uma luz quente (vitrines de loja com o dobro da chance). A escolha de cada janela é estável: o mesmo city.json acende as mesmas janelas em toda importação. Scripts definem CityImporter.LitWindows com uma fração entre 0 e 1. A luz é emissão, então também entra nos lightmaps.

![Unity · PBR](/images/ui/pbrHouse.png)

## 28. Usar fontes opcionais com chave de API {#keys}

A extração de mapas reais funciona sem chave: relevo Terrarium, imagem Sentinel-2 e vetores do OpenStreetMap. Provedores opcionais trazem dados mais nítidos quando você tem conta neles.

1. Abra **Preferências → Chaves de API**. Cada linha mostra o que o provedor acrescenta (relevo, imagem ou texturas), se há chave salva e o último teste.
2. Cole a chave e escolha **Testar e salvar**. O YmirLand consulta o provedor antes; chave recusada não é salva. **Testar** repete a verificação depois e **Remover** esquece a chave.
3. Em **Mapa real**, escolha **Relevo** (MapTiler ou OpenTopography COP30) e **Imagem** (MapTiler Satellite). **Detalhe da imagem** de ×2 a ×8 busca a imagem em zooms mais profundos, então a textura fica mais nítida que a grade de alturas. Até 64 blocos de imagem por extração.

![Preferências, aba Chaves de API](/images/ui/prefs-keys.png)

A chave fica protegida para o seu usuário do Windows (DPAPI) em `config/keys.json`, dentro da pasta do app, e nunca é mostrada de volta, nem na CLI nem nas ferramentas MCP: elas veem só os quatro últimos caracteres. Uma variável como `YMIRLAND_KEY_MAPTILER` vale mais que a chave salva e nunca é gravada. Cada extração lista as fontes no `metadata.json` (`sources`, `credits`). Provedores com chave têm termos próprios: leia antes de publicar um jogo ou mapa que use os dados deles. Os termos do MapTiler Cloud (lidos em 2026-12-22) proíbem exportar o conteúdo dos mapas sem acordo por escrito e limitam o plano grátis a uso não comercial.

Com uma chave do OpenRouter, `ymirland-cli generate-texture road_cobblestone --subject "paralelepípedo de granito cinza, molhado"` (ou a ferramenta MCP `generate_texture`) pede o material a um modelo de imagem, deixa a textura sem emendas e grava `textures/road_cobblestone/albedo.png` e `normal.png` na pasta do app. Copie essa pasta para o lado do city.json e o importador da Unity passa a usá-la. Cada chamada é cobrada na sua conta do OpenRouter.

## 29. Completar prédios com o Overture Maps {#overture}

Em muitas cidades ainda faltam prédios no OpenStreetMap. O Overture Maps publica os prédios do OSM e contornos traçados a partir de imagens (Google Open Buildings, Microsoft ML Buildings e outros), sem chave.

1. Em **Mapa real**, ligue **Vetores** e escolha **OpenStreetMap + Overture** em **Prédios**.
2. Busque a região. O YmirLand lê só os blocos do Overture de que a região precisa, da versão mais recente.
3. Os prédios do OSM ficam como estão. Quando o Overture tem altura, número de andares ou forma do telhado de um deles e o OSM não tem, a tag é completada. Prédios que faltam no OSM entram com o id `overture:<id GERS>` e uma tag `source` com o nome da base. Um contorno com mais de 30% sob um prédio do OSM é ignorado, então nenhum prédio aparece duas vezes.

O `metadata.json` informa as contagens em `overture` (`added`, `enriched`, `skipped`, `release`) e acrescenta o crédito do Overture. O tema de prédios é ODbL 1.0, como o OpenStreetMap. Se o Overture não responder, a extração mantém os prédios do OSM e registra `overture.unavailable`. A região vai até 16 blocos no zoom 14 (qualquer região de até cerca de 7 km de lado no equador; os blocos encolhem rumo aos polos).

Exemplo: um quarteirão de 450 m em Goiânia não tem prédios no OSM. Com o Overture ganha 242, e o importador da Unity monta todos como prédios modulares.

## 30. Relevo e imagem mais nítidos nos EUA com o USGS 3DEP e o NAIP {#usgs}

O relevo padrão (Terrarium) tem cerca de 30 m de detalhe real na maior parte do mundo, então zooms acima de 14 quase só acrescentam amostras suaves. Nos Estados Unidos, o USGS 3D Elevation Program publica relevo de lidar (1 m na maior parte do país, 10 m no resto), sem chave e em domínio público.

1. Em **Mapa real**, escolha **USGS 3DEP** em **Relevo**.
2. Suba o **Zoom** para 16 ou 17 (o Terrarium para no 15). No zoom 16 um pixel tem cerca de 1,9 m em San Francisco; no 17, cerca de 0,9 m. O limite de 16 blocos continua valendo, então o zoom 17 cobre cerca de 600 m.
3. Busque a região. O YmirLand pede ao serviço do USGS um GeoTIFF de ponto flutuante sobre o quadro de blocos e o reamostra para Web Mercator.

A extração credita o USGS no `metadata.json`. Falhas nos dados (mar ao lado de terra coberta) recebem a altura do terreno em volta. Fora dos Estados Unidos o serviço não tem dados, e a extração para com "USGS 3DEP covers the United States only".

Exemplo: em Twin Peaks (San Francisco, 880 m), o Terrarium no zoom 15 dá pixels de 3,8 m; o USGS 3DEP no zoom 16 dá pixels de 1,9 m, com cortes de rua, bordas de terraço e cristas que o Terrarium borra.

Relevo nítido sob imagem Sentinel-2 de 10 m parece borrado. Nas mesmas regiões, escolha **NAIP** em **Imagem**: fotos aéreas dos Estados Unidos (0,3 a 1 m, USDA National Agriculture Imagery Program pelo USGS, domínio público, sem chave). Com **Detalhe da imagem** ×4 no zoom 16, um pixel da textura tem cerca de 0,5 m. O NAIP vai até o zoom de imagem 19. Fora dos Estados Unidos o serviço devolve imagens pretas, e a extração para com "NAIP covers the United States only".

As fotos da região são salvas em JPEG (`texture.jpg` no ZIP), então os detalhes ×4 e ×8 ficam abaixo do limite de 6 MB de imagem de um grafo. Quando a região vai direto para o terreno (foto sobre o relevo a 100%, sem máscara), a exportação mantém a foto na resolução própria em `base-color.png` e nas texturas dos blocos da Unity, mesmo com um terreno menor. Exemplo: 1,4 km com NAIP ×4 e terreno 1025 dá uma foto de 2984 px (cerca de 0,5 m por pixel) sobre uma grade de alturas de 1,4 m.

## 31. Relevo de lidar holandês com o AHN {#ahn}

Nos Países Baixos, o Terrarium é quase um ruído plano: o país tem pouco relevo, e dados de 30 m não mostram diques, pedreiras ou aterros de estrada. O AHN (Actueel Hoogtebestand Nederland) é o modelo nacional de terreno por lidar, de 0,5 m, CC0, sem chave, servido pelo PDOK.

1. Em **Mapa real**, escolha **AHN** em **Relevo**.
2. Use **Zoom** 16 ou 17. No zoom 16 um pixel tem cerca de 1,5 m em Maastricht.
3. Busque a região.

O AHN é um modelo do chão: sob prédios e água não tem dado. O YmirLand preenche cada falha com o terreno em volta e suaviza o preenchimento, então um prédio não deixa degrau. Fora dos Países Baixos a extração para com "AHN covers the Netherlands only".

Exemplo: Sint-Pietersberg, em Maastricht (1,1 km). No zoom 15 o Terrarium mostra colinas suaves entre 46 e 103 m. O AHN no zoom 16 mostra a parede da pedreira, o Forte Sint Pieter, as trilhas e as margens do Jeker.

## 32. Relevo francês com o IGN RGE ALTI {#ign}

Na França, escolha **IGN RGE ALTI** em **Relevo**: o modelo nacional de terreno do IGN, de 1 m na maior parte do país e 5 m em parte das montanhas, sob a Licence Ouverte 2.0, sem chave, servido pela Géoplateforme. O zoom vai até 17.

O serviço reprojeta a grade Lambert-93 pelo vizinho mais próximo, então linhas e colunas se repetem, ainda mais onde o modelo é de 5 m. O YmirLand detecta as repetições, reconstrói a grade entre as linhas reais e suaviza na escala da ampliação, então as encostas saem sem degraus. A mesma correção vale para qualquer fonte GeoTIFF que repita linhas. Fora da França a extração para com "IGN RGE ALTI covers France only".

Exemplo: a encosta do vale de Chamonix sob o Mer de Glace (1,1 km, de 1.023 a 1.682 m). O Terrarium no zoom 15 mostra encostas suaves; o IGN no zoom 16 mostra as ruas e os prédios do fundo do vale, um aterro de ferrovia e as dobras da encosta.

## 33. Relevo alemão com o DGM1 NRW {#nrw}

Na Renânia do Norte-Vestfália, escolha **DGM1 NRW** em **Relevo**: o modelo de terreno por lidar de 1 m do estado, do Geobasis NRW, sob a Data Licence Germany Zero 2.0, sem chave. O zoom vai até 17. A Alemanha não tem um serviço nacional único: cada estado publica o próprio DGM1, então esta fonte cobre só a NRW. Fora dela o serviço recusa a região e a extração para com "DGM1 NRW covers North Rhine-Westphalia only".

Exemplo: Drachenfels, no Siebengebirge, sobre o Reno (1,1 km, de 47 a 324 m). O Terrarium no zoom 15 mostra duas colinas suaves; o DGM1 no zoom 16 mostra os penhascos, as pedreiras antigas, os terraços de vinhedo, as trilhas da floresta e a ferrovia à beira do rio.

## 34. Fotos aéreas nos Países Baixos, na França, na Alemanha e em São Paulo {#aerial}

Onde uma fonte nacional de lidar cobre a região, uma foto aérea nacional costuma cobrir também. Em **Imagem**, escolha:

- **PDOK Luchtfoto** nos Países Baixos (Beeldmateriaal Nederland, CC BY 4.0);
- **IGN BD ORTHO** na França (Licence Ouverte 2.0);
- **NRW DOP** na Renânia do Norte-Vestfália (Geobasis NRW, Data Licence Germany Zero 2.0);
- **Bayern DOP** na Baviera (DOP40, Bayerische Vermessungsverwaltung, CC BY 4.0);
- **GeoSampa** na cidade de São Paulo (ortofoto de 2020, Prefeitura de São Paulo, CC BY-SA 4.0). A licença é de compartilhamento igual: se você publicar algo feito com essa foto, credite a prefeitura e mantenha a mesma licença. Aqui não há uma fonte de lidar da cidade, então o relevo continua com uma fonte mundial.

Todas são sem chave e vão até o zoom de imagem 19 (**Detalhe da imagem** ×8 no zoom 16), com pixels entre 0,1 e 0,6 m. O YmirLand pede uma imagem em Web Mercator por bloco, como no NAIP. Fora da cobertura os serviços devolvem uma imagem lisa, e a extração para com "… covers … only". Pares que combinam com as seções anteriores: AHN com PDOK, IGN RGE ALTI com IGN BD ORTHO, DGM1 NRW com NRW DOP, DGM1 Bayern com Bayern DOP.

Na fronteira os serviços pintam o lado de fora de branco ou preto puro. Onde um bloco tem esses pixels, o YmirLand pede ao serviço uma pequena máscara de transparência, para que neve e telhados brancos fiquem, e completa o lado de fora com o Sentinel-2 (EOX), que também entra nos créditos. O preenchimento é mais grosso (10 m), mas a região não fica com mancha em branco.

## 35. Relevo da Baviera com o DGM1 Bayern {#bavaria}

Na Baviera, escolha **DGM1 Bayern** em **Relevo**: o modelo de terreno por lidar de 1 m do estado, da Bayerische Vermessungsverwaltung, sob CC BY 4.0, sem chave. O zoom vai até 17. O estado publica o modelo em blocos de 1 km no fuso UTM 32 (EPSG:25832); o YmirLand baixa os blocos que cobrem a região (no máximo 25, ou 25 km²) e amostra cada pixel neles. Se ele pedir, escolha uma região menor ou um zoom maior.

Regiões na fronteira são comuns nos Alpes. Onde o DGM1 não tem dados (Áustria, Tchéquia, os estados vizinhos), o YmirLand completa com o Terrarium e mistura os dois ao longo de 16 pixels do lado bávaro, para a fronteira não virar um paredão; as duas fontes entram nos créditos. Uma região sem nenhum bloco bávaro para com "DGM1 Bavaria covers Bavaria only".

Exemplo: o cume do Zugspitze, na fronteira com a Áustria (1,1 km, de 2.170 a 2.962 m). O Terrarium no zoom 15 mostra um maciço suave; o DGM1 no zoom 16 mostra as cristas, as ravinas e o cume a 2.962 m, com o lado austríaco vindo do Terrarium.

## 36. Prédios e ruas sem o Overpass {#overture-source}

Os servidores públicos do Overpass vivem ocupados (502, 504 ou uma página HTML no lugar dos dados). O Overture Maps publica as feições do OpenStreetMap, mais contornos de prédios traçados a partir de imagens, em arquivos que o YmirLand lê com o DuckDB, sem chave.

![Mapa real depois de o Overpass falhar: o aviso diz qual fonte foi usada](/images/ui/vectorSources.png)

1. Em **Mapa real**, ligue **Vetores**. **Ruas e prédios** é a fonte principal e **Se falhar, usar** é a reserva. O padrão é **OpenStreetMap · Overpass** com o **Overture Maps** de reserva.
2. Para mudar:
   - escolha **Nenhuma** em **Se falhar, usar** para usar só a fonte principal; se ela falhar, a região vem sem ruas e prédios;
   - escolha **Overture Maps** em **Ruas e prédios** para consultar o Overture primeiro; as duas fontes trocam de lugar.
3. **Importar área**. Se a reserva foi usada, um aviso em **Área pronta** diz qual fonte falhou e qual respondeu. A escolha fica guardada neste computador.

O próprio OpenStreetMap tenta mais de um servidor: o Overpass e, com **private.coffee** ligado, o segundo servidor do Overpass e, em regiões pequenas, a API do OSM. Com uma reserva escolhida, um servidor ocupado é tentado de novo uma vez em vez de três, para a reserva começar antes, e o Overpass tem no máximo 60 segundos de silêncio por servidor e cerca de 90 segundos no total numa região grande. Sem reserva, cada servidor pode levar até 105 segundos.

A primeira importação pelo Overture baixa a extensão `httpfs` do DuckDB (cerca de 28 MB, uma vez) para a pasta do app.

Pela linha de comando: `ymirland-cli extract-area --south -23.550 --west -46.680 --north -23.532 --east -46.660 --zoom 14 --vectors --vector-sources="osm overture"`. A lista é a ordem; um id sozinho significa sem reserva.

O `city.json` tem o mesmo formato nas duas fontes: prédios e `building:part`, ruas com nome, pontes, túneis, níveis e pavimento, água, uso do solo, florestas e árvores mapeadas. Os ids do Overture são `overture:<id GERS>`. O `metadata.json` diz qual fonte foi usada (`sources.vectors`, e o servidor em `vector_source`), a versão e as contagens do Overture (`overture`) e cada tentativa que falhou (`vector_failures`). Um resultado nunca mistura as duas, então nenhuma rua ou prédio aparece duas vezes.

**O que o Overture não tem:** o número de faixas das ruas. Uma rua sem largura própria recebe a largura da sua classe, então avenidas largas podem sair mais estreitas que com o OpenStreetMap. Numa região de 2 km de São Paulo, isso mudou a largura de 10% da extensão das ruas; prédios, alturas, partes, nomes, pontes e árvores bateram, e o Overture trouxe 6% mais prédios.

A versão é descoberta sozinha. Cada região fica no cache de downloads por 30 dias, e importá-la de novo não usa a rede. Os dados são ODbL 1.0, como os do OpenStreetMap.

## 37. Relevo do mundo com o Copernicus DEM {#copernicus}

O Copernicus DEM GLO-30 cobre o mundo com cerca de 30 m, direto do bucket público da AWS, sem chave.

1. Em **Mapa real**, escolha **Copernicus GLO-30 · AWS** em **Relevo**. O zoom do bloco vai até 14.
2. **Importar área**. Só são baixadas as partes dos arquivos que a região usa, e elas ficam em cache.

Ele é um modelo de **superfície**: copas de árvores e prédios entram nas alturas. Numa cidade ou floresta, o chão fica abaixo do que você recebe. O mar vale 0 m. Alguns países (Armênia e Azerbaijão, por exemplo) não são publicados a 30 m; ali o YmirLand usa o modelo de 90 m.

O Terrarium continua sendo o padrão. Na mesma região de São Paulo os dois concordam bem (correlação 0,96); o Copernicus fica 5,7 m mais baixo em média e vai de 733 a 822 m, contra 739 a 835 m.

A licença pede este aviso, que o YmirLand acrescenta aos metadados e mostra sobre a vista: "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved". As organizações responsáveis pelo programa Copernicus não assumem responsabilidade pelo seu uso.

## 38. Inserir e conectar nodes mais rápido {#quick}

1. Com o ponteiro sobre o grafo, aperte **Tab** ou clique em **+**. Digite o nome ou as iniciais e, se quiser, a
   intensidade: `er 70` insere **Erosão por rios** em 70. **Enter** insere no ponteiro, já ligado ao node selecionado.

![Inserir node pelo nome](/images/ui/quick-insert.png)

2. Uma entrada que ainda precisa de fonte aparece marcada no node. **Conectar para mim** liga as entradas livres ao node
   mais próximo do tipo certo.
3. A **saída final** é o node com a bandeira; é ela que a exportação grava. O node selecionado só comanda as vistas.
   Clique com o botão direito num node e escolha **Usar como saída final** para mudar a bandeira.
4. **Exportar também** põe os mapas de outros nodes no ZIP, na pasta `layers`.

## 39. Colorir um terreno com paletas de satélite {#surface}

![Cor de satélite com as paletas](/images/ui/colour-ramps.png)

1. Ligue uma altura em **Cor de satélite** e escolha uma das 40 paletas, agrupadas por paisagem. As cores seguem
   altitude, inclinação, fluxo da água ou vãos; conecte uma máscara para que sigam ela. **Grão** e **Variação natural**
   quebram as faixas. As paletas foram medidas em imagens abertas do Sentinel-2 (EOX, CC BY 4.0).
2. **Camada de textura** põe a cor B sobre a cor A. Ligue o relevo em C para escolher onde, por altitude e inclinação. Os
   modos de mistura funcionam como num editor de imagens.
3. **Desgaste da cor** acrescenta sujeira nos vãos, bordas gastas e escorridos. **Cor levada pela água** arrasta as cores
   morro abaixo pelos riachos.
4. **Altitude e inclinação** faz o mesmo tipo de escolha como máscara, com a direção da encosta.

## 40. Erodir com rios e cobrir de neve {#rivers}

1. **Erosão por rios** abre vales conectados. **Tipo** escolhe **Vales abertos**, com planos limpos e bacias cheias, ou
   **Ravinas finas**. **Vales grandes** e **Vales finos** definem a escala, **Corte vertical** a
   profundidade dos rios, **Depósito** quanto material assenta e **Ângulo de repouso** quão íngremes ficam as margens.
   Mude a **Variante** para outra drenagem com os mesmos ajustes. **Encher os vales** espalha o sedimento no fundo dos
   vales, quase plano. Para cascalho ao pé dos paredões, adicione **Deslizamento** e escolha o **Tipo** **Encosta de
   cascalho**: as cristas ficam nítidas e o material para no **Ângulo de repouso**. **Assentar no ângulo** acomoda todas
   as encostas nesse ângulo e enche as dobras com material fino.
2. **Neve** acumula acima da **Linha da neve**. **Avalanches** tira a neve das encostas íngremes, **Derretimento** tira
   mais do lado voltado para o sol e **Vento** acumula no lado abrigado. **Cobrir o detalhe** faz a neve espessa esconder
   o relevo, e **Neve funda** põe até três vezes mais.
3. Os dois têm **Mapas desta simulação** em Propriedades: fluxo, desgaste e depósitos, ou neve e avalanches. Um clique
   insere o mapa como máscara, usando a mesma simulação, sem calcular duas vezes.
4. **Níveis** muda a faixa e a curva de uma altura, **Combinar alturas** junta duas com nove modos e **Células** faz
   picos, fendas ou placas.
5. Para rocha, **Camadas de rocha** corta degraus inclinados, **Afloramentos** faz blocos romperem as encostas
   (aumente **Cobrir o terreno** para quebrar tudo em degraus) e **Fraturas** abre fendas. **Vales de geleira** escava
   como o gelo: **Vales em U** ou **Camada larga de gelo**. **Rampa** faz uma encosta, um cone ou uma
   cúpula para começar.
6. **Montanha**, **Cristas**, **Vulcão**, **Cânion** e **Arquipélago** têm um **Tipo**. **Natural (cristas e vales)** ergue
   o terreno enquanto os rios cortam, então a forma já nasce com vales conectados. **Clássico** é a forma anterior;
   projetos salvos continuam com ela, e mundos em blocos sempre a usam.

Estes nodes são modelos numéricos ajustados pela aparência. Eles não preveem um lugar real.

## 41. Trazer alturas de outras ferramentas de terreno {#height-files}

Solte um arquivo de altura no grafo, ou insira **Mapa de altura** e escolha o arquivo em Propriedades.

| Arquivo | Observações |
| --- | --- |
| `.ter` | terreno do Terragen, com alturas e largura |
| `.asc` | grade ASCII da Esri; falhas são preenchidas pelo chão em volta |
| `.hgt` | bloco SRTM; use um nome como `S23W044.hgt` para a largura certa |
| `.tif`, `.tiff` | 16 bits ou ponto flutuante de 32 bits |
| `.exr` | primeiro canal de um arquivo plano, sem compressão ou com ZIP |
| `.r16`, `.raw`, `.r32` | grade quadrada sem cabeçalho, little-endian |
| `.png` | cinza de 16 bits |

Quando o arquivo informa alturas e largura em metros, o YmirLand preenche os campos; senão, do preto ao
branco vale a altura definida na aba **Terreno**. Uma grade que não é quadrada fica só com o meio. Até 40 MB no app e 256 MB com
`ymirland-cli read-height-file --file Hills.ter`.

Estes são os formatos abertos que a maioria das ferramentas de terreno exporta. Arquivos de projeto de outras
ferramentas (os nodes e ajustes delas) não são lidos.

## 42. Continuar importando quando um serviço de mapas cai {#fallbacks}

Relevo, imagem e ruas têm cada um uma fonte principal e reservas. Uma reserva só é consultada quando a fonte anterior falha.

1. Em **Mapa real**, em **Fontes e qualidade**, escolha **Relevo** e **Imagem**. **Se falhar, usar**, logo abaixo de cada um, é a reserva. O padrão não pede chave: **Terrarium** e depois **Copernicus GLO-30**; **Sentinel-2 · EOX** e depois **Sentinel-2 · AWS**.
2. **E depois** acrescenta mais uma. **Nenhuma** desliga as reservas: se a fonte principal falhar, a importação para e diz o motivo. A escolha fica guardada neste computador.
3. **Importar área**. Quando uma reserva foi usada, **Área pronta** diz qual fonte falhou e qual respondeu. Passe o mouse sobre o aviso para ler o motivo.

Só aparecem como reserva as fontes que podem cobrir a região. Se a reserva não alcança o detalhe de imagem que você pediu, a imagem mantém o tamanho e tem menos detalhe.

**Sentinel-2 · AWS** também pode ser a imagem principal. Ela lê cenas recentes do Sentinel-2 (de 2021 em diante) no lugar do mosaico de 2016: cerca de 10 m por pixel, com preferência para céu limpo e sol alto. Uma cena ainda pode ter uma nuvem pequena, e a região pode ter no máximo 1,5 grau de largura. O Copernicus como reserva é um modelo de superfície: copas e prédios fazem parte das alturas.

Pela linha de comando: `ymirland-cli extract-area ... --elevation terrarium --elevation-fallbacks="copernicus" --imagery eox --imagery-fallbacks=""`. Uma lista vazia significa sem reserva. O `metadata.json` traz as fontes usadas em `sources` e o que falhou em `elevation_failures` e `imagery_failures`.

## 43. Adicionar a sua fonte de mapa {#own-sources}

Muitas cidades e órgãos públicos publicam fotos e relevo que o YmirLand não lista. Adicione o serviço uma vez e use como os outros.

![Suas fontes de mapa, com um serviço que respondeu](/images/ui/own-sources.png)

1. Ponha a caixa sobre um lugar que o serviço cobre. O teste usa o centro da caixa.
2. Em **Mapa real**, escolha **Suas fontes de mapa…**.
3. Preencha **Nome**, o que ela **Fornece** (imagem ou relevo) e o **Serviço**:
   - **Blocos (XYZ)**: um endereço com `{z}`, `{x}` e `{y}`, ou `{-y}` quando as linhas contam do sul;
   - **WMS**: o endereço do serviço e o nome da **Camada**, como aparece no documento GetCapabilities dele.
4. No relevo, os blocos guardam metros como cores: escolha **Terrarium** ou **Terrain-RGB**. Um WMS precisa enviar um GeoTIFF com alturas em metros.
5. Se o serviço pede chave, escreva `{key}` no lugar dela no endereço e preencha **Chave**.
6. Escreva o **crédito** que a licença pede, confirme que os termos permitem baixar e exportar os dados e escolha **Testar e salvar**. Nada é salvo quando o serviço não responde.

A fonte nova já fica selecionada e também pode ser uma reserva. Onde ela não tem blocos, o Sentinel-2 ou o Terrarium completam. Além do **zoom máximo**, os blocos dela são ampliados.

**Conferir os direitos cabe a você.** Muitos serviços comerciais (Google Maps, Mapbox, HERE e outros) proíbem guardar ou exportar os dados, mesmo com chave paga. O seu crédito e a data em que você confirmou os termos ficam salvos em toda região feita com a fonte.

A chave fica protegida como as outras chaves de API, só viaja por HTTPS e nunca é mostrada de novo. Endereços do seu computador ou da rede local são recusados, inclusive em redirecionamentos, e o proxy do sistema não é usado.

Pela linha de comando: `ymirland-cli add-source "Minha cidade" --kind imagery --service wms --url https://example.org/wms --layer ortho --credit "Prefeitura de Exemplo, CC BY 4.0" --rights --lat -23.5 --lon -46.6` e depois `--imagery custom:minha-cidade`. `list-sources`, `test-source` e `remove-source` cuidam delas. Clientes MCP podem usar uma fonte, mas não adicionar: uma pessoa precisa confirmar os termos.

## 44. Quebrar a rocha e deixar cair {#rockfall}

1. Adicione **Camadas de rocha** depois de um relevo. **Lâminas inclinadas** desenha camadas longas pelo terreno todo, inclusive no plano, com algumas falhas; **Degraus** segue a altitude, como antes. **Força do relevo** passa do tamanho natural: em 100 as camadas remodelam o terreno.
2. Em **Fraturas**, **Blocos deslocados** faz cada pedaço entre as fendas afundar e inclinar por conta própria.
3. Adicione **Queda de rochas** por último. Pedaços se soltam das paredes mais íngremes que o **ângulo de repouso**, rolam e param. Os pequenos se acumulam como cascalho; os grandes ficam como pedras soltas.
   - **Número de pedras** chega a 120.000 pedaços, cada um acompanhado separadamente. **Tamanho das pedras** é o da maior.
   - **Quique** leva as pedras mais longe e espalha para os lados.
4. Em **Mapas desta simulação**, adicione **Pedras**, **Cascalho**, **Caminhos** ou **Cicatrizes** como máscaras, por exemplo para colorir só o entulho.

Pedras e encostas são medidas em metros: elas usam a largura do terreno. Uma pedra menor que uma amostra só conta como cascalho, então aumente a resolução para ver as pequenas. Pelo mesmo motivo, a Erosão por rios em **Vales abertos** suaviza as margens de um terreno alto para a sua largura.

## 45. Dunas, rios sinuosos e plantas {#dunes-rivers-plants}

Três simulações mudam o terreno e deixam mapas para colorir. Adicione cada mapa como máscara em **Mapas desta simulação**. Tamanhos e inclinações são medidos em metros, então a largura do terreno importa.

**Dunas ao vento** carrega areia a partir do lado de onde o vento sopra.

1. Ajuste **Vento vem de** pela bússola: 270 é vento de oeste. O lado comprido de cada duna fica virado para ele.
2. **Quantidade de areia** vai de dunas isoladas sobre a rocha até um mar de areia. **Tamanho das dunas** é a distância entre as cristas.
3. **Vento que muda** faz ele soprar de dois lados, um de cada vez, e quebra as cristas longas em outras menores e cruzadas.
4. Atrás de um morro o ar fica calmo e a areia se acumula ali. **Ar calmo** é essa zona; **Areia** e **Cristas das dunas** são os outros mapas.

**Rio sinuoso** encontra o rio mais longo do terreno e deixa ele se mover. As curvas crescem, descem o rio e são cortadas.

1. **Tempo de movimento** é há quanto tempo o rio se move. **Largura do rio** também define o tamanho das curvas.
2. **Encostas firmes** segura o rio dentro do vale. Uma máscara no node diz onde as margens podem ceder.
3. Mapas: **Água do rio**, **Leitos antigos** (mais claros onde o rio passou por último), **Lagoas de meandro**, **Várzea** e **Bancos de areia**. Em terreno íngreme o rio corre reto, então ele começa a serpentear onde a inclinação diminui.

**Vegetação em cadeia** faz crescer capim, depois arbustos, árvores jovens e floresta madura; cada um prepara o solo para o próximo.

1. **Passos** é o tempo. **Limite das árvores**, **Linha da água** e **Umidade** dizem onde as plantas vivem; encostas viradas para **Sol vem de** são mais secas.
2. **Zonas mortas** abre falhas de vento, fogo e seca. O capim volta primeiro. Elas também são um mapa.
3. **Altura das copas** eleva o terreno sob as árvores. Em 0 a altura não muda e só os mapas são feitos.

## 46. Terrenos grandes e a placa de vídeo {#large-terrains}

A erosão por rios, a neve, as encostas que deslizam e os nodes de água rodam na placa de vídeo quando o computador tem uma. O resultado é o mesmo do processador, com diferenças pequenas demais para ver. **Preferências → Geral** mostra a placa e permite desligá-la.

1. Em **Propriedades → Terreno**, mude **Resolução** para 4097 ou 8193.
2. As vistas continuam rápidas: elas calculam até 2049 amostras. Para ver 4097, escolha esse valor em **Qualidade**, no botão **Exibição** da vista.
3. **Exportar** calcula o tamanho inteiro. Antes, veja o **Pico estimado** em **Saída**.

Em um computador com uma RTX 3060 Ti, exportar o modelo **Montanhas** com todos os arquivos extras levou 28 segundos em 2049, menos de 2 minutos em 4097 e 7 minutos em 8193, com 9 GB de memória. A erosão foi 6, 12 e 29 segundos desse tempo.

- Acima de 4097, os rios são desenhados em 4097 e o terreno acrescenta o próprio relevo fino.
- **Afloramentos**, **Fraturas**, **Cor levada pela água** e **Desgaste da cor** rodam no processador e levam vários minutos em 8193.
- Um grafo pode ocupar um terço da memória do computador por vez. Se o app pedir para reduzir a resolução, use um tamanho menor ou menos nodes com textura.
- Um terreno da Unity tem no máximo 4097 amostras por lado: use blocos **2 × 2** para 8193. Um Landscape da Unreal é feito em até 2017.

Pela linha de comando: `ymirland-cli graphics-card` mostra a placa e `ymirland-cli graphics-card --no-use` a desliga.

## 47. Levar alturas para outros programas {#exchange-formats}

Em **Propriedades → Saída**, marque os arquivos que entram no ZIP em **Mais arquivos no ZIP**:

| Arquivo | O que tem | Para que serve |
| --- | --- | --- |
| `height.exr` | alturas em metros, 32 bits | deslocamento no Blender, Houdini, Maya e em programas de composição |
| `height.tif` | alturas em metros, 32 bits, com os metros por amostra | mapas e outras ferramentas de terreno |
| `terrain.glb` | malha com cor, rugosidade, sombra e relevo | páginas web, Blender, Godot e visualizadores |

- Uma saída de máscara gera `mask.exr` e `mask.tif`, e os nodes marcados para exportar ganham os deles em `layers/`.
- Os arquivos de 32 bits guardam todos os dígitos; o PNG de 16 bits e o R16 têm 65.536 degraus entre o ponto mais baixo e o mais alto.
- A malha do GLB tem 513 vértices por lado, ou os escolhidos por **Erro alvo da malha**. O relevo mais fino fica no mapa de normais. As imagens têm até 4097 pixels por lado.
- O app também lê alturas em `.exr`: adicione como os outros [arquivos de altura](#height-files).

Pela linha de comando: `ymirland-cli build-terrain Fjord --formats '["exr","tiff","glb"]'`.
