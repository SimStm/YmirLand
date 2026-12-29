# Ferramentas MCP

Gerada por `scripts/docs_reference.py` a partir das features do app. Não edite à mão.

Cada ferramenta é uma feature do YmirLand, com o mesmo nome e os mesmos argumentos da linha de comando ([Referência da linha de comando](../reference/cli.md)). Caminhos são relativos à pasta do app; um caminho absoluto precisa estar dentro da pasta do app ou de uma pasta dada com `--allow`.

## App e pasta do app {#app}

### `app_info` {#app_info}

**Informações do app.** Nome, versão, a pasta do app e as subpastas, a extensão do arquivo de projeto e o número de features. Só leitura (não muda nada).

Sem argumentos.

### `set_home` {#set_home}

**Trocar a pasta do app.** Usa outra pasta para projetos, exemplos e configurações daqui em diante (fica salvo). Com copy, o conteúdo da pasta atual é copiado para lá antes. Nada é apagado. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `path` **obrigatório** | string | Caminho completo da nova pasta do app; criada se não existir. |
| `copy` | boolean | Copiar o conteúdo da pasta atual para a nova. (padrão: `false`) |

### `graphics_card` {#graphics_card}

**Placa de vídeo.** A placa que roda as simulações de erosão e de encostas, e se está em uso. Sem placa, ou com use false, o processador faz o mesmo trabalho, mais devagar. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `use` | boolean | Usar a placa. Sem o parâmetro: só informa. |

### `list_sources` {#list_sources}

**Suas fontes de mapa.** Serviços de mapa que você adicionou para imagem ou relevo. As chaves nunca aparecem. Só leitura (não muda nada).

Sem argumentos.

### `add_source` {#add_source}

**Adicionar fonte de mapa.** Adiciona um serviço público XYZ ou WMS como fonte de Extrair região, depois de pedir um bloco a ele. Você confirma que os termos dele permitem baixar e exportar os dados. Não disponível para MCP nem outros apps. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `name` **obrigatório** | string | Nome mostrado nas listas. |
| `kind` **obrigatório** | string | O que ela fornece. (valores: `imagery`, `elevation`) |
| `service` **obrigatório** | string | xyz (blocos) ou wms. (valores: `xyz`, `wms`) |
| `url` **obrigatório** | string | xyz: o endereço com {z}, {x}, {y} (ou {-y}). wms: o endereço do serviço. {key} fica no lugar da chave. |
| `credit` **obrigatório** | string | Crédito que a licença pede; acompanha cada região. |
| `rights` **obrigatório** | boolean | Você confirma que os termos permitem baixar e exportar. |
| `key` | string | Chave do serviço, guardada protegida. |
| `layer` | string | wms: nome da camada. |
| `version` | string | wms: versão do protocolo. (valores: `1.3.0`, `1.1.1`; padrão: `1.3.0`) |
| `format` | string | wms: formato da imagem. Padrão image/jpeg, ou image/tiff com alturas em metros para relevo. (valores: `image/jpeg`, `image/png`, `image/tiff`, `image/geotiff`) |
| `encoding` | string | relevo xyz: como as cores guardam os metros. (valores: `terrarium`, `terrain_rgb`; padrão: `terrarium`) |
| `max_zoom` | integer | Zoom máximo do serviço. Padrão 18 para imagem, 14 para relevo. (1–22) |
| `lat` | number | Latitude do teste. (padrão: `0`; -85–85) |
| `lon` | number | Longitude do teste. (padrão: `0`; -180–180) |
| `test` | boolean | Pedir um bloco antes de salvar. (padrão: `true`) |

### `test_source` {#test_source}

**Testar fonte de mapa.** Pede a uma fonte que você adicionou um bloco de um lugar. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `source` **obrigatório** | string | Id de uma fonte que você adicionou, como custom:minha-cidade. |
| `lat` | number | Latitude do teste. (padrão: `0`; -85–85) |
| `lon` | number | Longitude do teste. (padrão: `0`; -180–180) |

### `remove_source` {#remove_source}

**Remover fonte de mapa.** Esquece uma fonte que você adicionou e a chave dela. As regiões já feitas com ela continuam. Remove dados: confirme com o usuário antes.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `source` **obrigatório** | string | Id de uma fonte que você adicionou, como custom:minha-cidade. |

### `list_keys` {#list_keys}

**Chaves de API.** Provedores opcionais, se há chave salva (mascarada, nunca a chave) e o resultado do último teste. Só leitura (não muda nada).

Sem argumentos.

### `geography_cache` {#geography_cache}

**Cache de downloads.** Tamanho do cache de downloads de mapas e relevo (<pasta do app>/cache/geography, mantido abaixo de 2 GB, saindo os mais antigos); clear esvazia. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `clear` | boolean | Apagar todos os downloads em cache. (padrão: `false`) |

### `save_key` {#save_key}

**Salvar chave de API.** Testa a chave com o provedor e salva, protegida para este usuário do Windows. Chave recusada não é salva. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `provider` **obrigatório** | string | Provedor da chave. (valores: `maptiler`, `opentopography`, `openrouter`) |
| `key` **obrigatório** | string | A chave. |
| `test` | boolean | Testar com o provedor antes de salvar. (padrão: `true`) |

### `test_key` {#test_key}

**Testar chave de API.** Pergunta ao provedor se a chave salva ainda vale. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `provider` **obrigatório** | string | Provedor da chave. (valores: `maptiler`, `opentopography`, `openrouter`) |

### `generate_texture` {#generate_texture}

**Gerar textura.** Pede ao OpenRouter (sua chave salva, cobrado na sua conta) a foto de um material; salva sem emendas, com mapa de normais, em textures/<nome>/ da pasta do app: a pasta que o importador de cidades da Unity lê. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `name` **obrigatório** | string | Nome da textura, como facade_brick_red ou road_asphalt_new. |
| `subject` **obrigatório** | string | Como o material é. |
| `model` | string | Modelo de imagem do OpenRouter. (padrão: `google/gemini-3.1-flash-image`) |
| `size` | integer | Lado em pixels. (valores: `512`, `1024`, `2048`; padrão: `1024`) |
| `normal` | boolean | Gerar também o mapa de normais. (padrão: `true`) |

### `delete_key` {#delete_key}

**Remover chave de API.** Esquece a chave salva de um provedor. Remove dados: confirme com o usuário antes.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `provider` **obrigatório** | string | Provedor da chave. (valores: `maptiler`, `opentopography`, `openrouter`) |

## Projetos {#projects}

### `list_projects` {#list_projects}

**Listar projetos.** Os projetos da pasta do app (projects/) e, com samples, os exemplos (samples/). Só leitura (não muda nada).

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `samples` | boolean | Listar também os exemplos. (padrão: `false`) |

### `new_project` {#new_project}

**Novo projeto.** Cria uma pasta de projeto em projects/ com o documento, assets/ e exports/; vazia ou cópia de um exemplo. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `name` **obrigatório** | string | Nome do projeto (também o nome da pasta e do arquivo). |
| `sample` | string | Começar deste exemplo (veja list_projects com samples). |

### `read_project` {#read_project}

**Ler um projeto.** O documento do projeto (migrado para o formato atual) e onde ele está. Só leitura (não muda nada).

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `project` **obrigatório** | string | Projeto: o nome dele na pasta do app (projects/ ou samples/), a pasta dele ou o arquivo do documento (*.ymirland). Caminhos relativos partem da pasta do app. |

### `save_project` {#save_project}

**Salvar um projeto.** Substitui o documento do projeto por um novo inteiro (validado antes; nada é gravado se for inválido). Cria o projeto quando save_as dá um nome novo. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `project` | string | Projeto: o nome dele na pasta do app (projects/ ou samples/), a pasta dele ou o arquivo do documento (*.ymirland). Caminhos relativos partem da pasta do app. |
| `document` **obrigatório** | object | O documento inteiro, como read_project devolve. |
| `save_as` | string | Salvar como um projeto novo com este nome (aí project não é preciso). |
| `thumbnail` | boolean | Desenhar também as imagens do projeto (veja project_thumbnail). (padrão: `true`) |

### `project_thumbnail` {#project_thumbnail}

**Desenhar as imagens do projeto.** Desenha o resultado final em 3D, sempre da mesma posição, e visto de cima. As duas imagens ficam dentro do documento, para a tela de boas-vindas e o gerenciador de arquivos, e ao lado dele como thumbnail.jpg e thumbnail-map.jpg. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `project` **obrigatório** | string | Projeto: o nome dele na pasta do app (projects/ ou samples/), a pasta dele ou o arquivo do documento (*.ymirland). Caminhos relativos partem da pasta do app. |
| `width` | number | Largura do terreno em metros quando ele não tem uma própria. (padrão: `2000`; 0.001–100000000) |

### `validate_project` {#validate_project}

**Validar um projeto.** Confere o documento e os arquivos para os quais ele aponta; lista cada problema. Só leitura (não muda nada).

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `project` **obrigatório** | string | Projeto: o nome dele na pasta do app (projects/ ou samples/), a pasta dele ou o arquivo do documento (*.ymirland). Caminhos relativos partem da pasta do app. |

### `export_project` {#export_project}

**Exportar um projeto.** Grava os itens em JSON ou CSV na pasta exports/ do projeto (ou em out). Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `project` **obrigatório** | string | Projeto: o nome dele na pasta do app (projects/ ou samples/), a pasta dele ou o arquivo do documento (*.ymirland). Caminhos relativos partem da pasta do app. |
| `format` | string | Formato do arquivo. (valores: `json`, `csv`; padrão: `json`) |
| `out` | string | Arquivo de saída no lugar de exports/<nome>.<formato>. |

### `project_history` {#project_history}

**Histórico do projeto.** Lista versões salvas e relatórios de exportação. Só leitura (não muda nada).

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `project` **obrigatório** | string | Projeto: o nome dele na pasta do app (projects/ ou samples/), a pasta dele ou o arquivo do documento (*.ymirland). Caminhos relativos partem da pasta do app. |

### `read_revision` {#read_revision}

**Ler versão.** Lê uma versão validada sem substituir o projeto. Só leitura (não muda nada).

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `project` **obrigatório** | string | Projeto: o nome dele na pasta do app (projects/ ou samples/), a pasta dele ou o arquivo do documento (*.ymirland). Caminhos relativos partem da pasta do app. |
| `revision` **obrigatório** | string | Identificador da versão em project-history. |

## Notas e arquivos do projeto {#items}

### `add_item` {#add_item}

**Adicionar um item.** Adiciona um item ao projeto (um nome livre é usado quando o nome já existe). Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `project` **obrigatório** | string | Projeto: o nome dele na pasta do app (projects/ ou samples/), a pasta dele ou o arquivo do documento (*.ymirland). Caminhos relativos partem da pasta do app. |
| `name` **obrigatório** | string | Nome do item. |
| `kind` | string | Tipo do item. (valores: `note`, `task`, `asset`) |
| `color` | string | Cor do item. (valores: `slate`, `green`, `blue`, `amber`, `violet`, `red`) |
| `size` | number | Tamanho, de 0 a 100. (0–100) |
| `notes` | string | Notas. |

### `update_item` {#update_item}

**Alterar um item.** Altera campos de um item; o projeto não é gravado quando um valor é inválido. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `project` **obrigatório** | string | Projeto: o nome dele na pasta do app (projects/ ou samples/), a pasta dele ou o arquivo do documento (*.ymirland). Caminhos relativos partem da pasta do app. |
| `item` **obrigatório** | string | Id do item (veja read_project). |
| `name` | string | Novo nome. |
| `kind` | string | Tipo do item. (valores: `note`, `task`, `asset`) |
| `color` | string | Cor do item. (valores: `slate`, `green`, `blue`, `amber`, `violet`, `red`) |
| `size` | number | Tamanho, de 0 a 100. (0–100) |
| `enabled` | boolean | Ativo. |
| `notes` | string | Notas. |

### `remove_items` {#remove_items}

**Remover itens.** Remove itens do projeto. Os arquivos dos assets continuam em assets/. Remove dados: confirme com o usuário antes.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `project` **obrigatório** | string | Projeto: o nome dele na pasta do app (projects/ ou samples/), a pasta dele ou o arquivo do documento (*.ymirland). Caminhos relativos partem da pasta do app. |
| `items` **obrigatório** | list of string | Ids dos itens. |

### `import_asset` {#import_asset}

**Importar um arquivo.** Copia um arquivo para a pasta assets/ do projeto e adiciona um item asset que aponta para ele. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `project` **obrigatório** | string | Projeto: o nome dele na pasta do app (projects/ ou samples/), a pasta dele ou o arquivo do documento (*.ymirland). Caminhos relativos partem da pasta do app. |
| `file` **obrigatório** | string | O arquivo a copiar. |
| `name` | string | Nome do item (padrão: o nome do arquivo). |

## Outros apps do Forge {#apps}

### `list_apps` {#list_apps}

**Listar apps do Forge.** Os outros apps do SIMSDEV Forge encontrados neste computador (programas instalados ou pastas de código), como cada um foi achado e, com probe, a versão e as features. Só leitura (não muda nada).

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `probe` | boolean | Rodar a CLI de cada app para ler a versão e as features (mais lento). (padrão: `false`) |

### `link_app` {#link_app}

**Vincular um app do Forge.** Usa o app deste caminho: a pasta do programa (com <app>.exe e <app>-cli.exe), o programa da CLI ou a pasta do código-fonte (com a .venv). Fica salvo nas configurações. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `path` **obrigatório** | string | Pasta ou programa do outro app. |

### `unlink_app` {#unlink_app}

**Desvincular um app do Forge.** Esquece o caminho escolhido para um app; ele volta a ser encontrado automaticamente. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `app` **obrigatório** | string | O id (slug) do app, ex.: pbrokkr. |

### `call_app` {#call_app}

**Usar outro app do Forge.** Roda uma feature de outro app do Forge (o manifest dele lista as features) e devolve o resultado JSON; ou, para um app sem o contrato de apps do Forge, roda a CLI dele com argumentos (argv). Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `app` **obrigatório** | string | O id (slug) ou o nome do app. |
| `feature` | string | A feature a rodar. |
| `arguments` | object | Os argumentos da feature. |
| `argv` | list of string | Argumentos da CLI, no lugar de feature. |
| `timeout` | integer | Segundos de espera (padrão 600). (1–7200) |

## Terreno {#terrain}

### `terrain_library` {#terrain_library}

**Biblioteca de terrenos.** Lê a coleção portátil. Só leitura (não muda nada).

Sem argumentos.

### `import_presets` {#import_presets}

**Importar presets.** Importa uma coleção sem substituir nomes. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `collection` **obrigatório** | object | Coleção portátil de terrenos. |
| `revision` **obrigatório** | string | Revisão atual da biblioteca. |

### `remove_preset` {#remove_preset}

**Remover preset.** Remove um preset local. Remove dados: confirme com o usuário antes.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `name` **obrigatório** | string | Nome do preset. |
| `revision` **obrigatório** | string | Revisão atual da biblioteca. |

### `cook_preset` {#cook_preset}

**Renderizar preset de terreno.** Gera camadas raster de um preset portátil. Só leitura (não muda nada).

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `collection` **obrigatório** | object | Coleção portátil de terrenos. |
| `name` **obrigatório** | string | Nome do preset. |

### `extension_catalog` {#extension_catalog}

**SDK de extensões de grafo.** Lista operadores aceitos, portas tipadas e limites das extensões. Só leitura (não muda nada).

Sem argumentos.

### `create_extension` {#create_extension}

**Criar extensão de grafo.** Converte a saída selecionada e seus antecessores no grupo em um manifesto da API v1. Só leitura (não muda nada).

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `name` **obrigatório** | string | Nome da extensão. |
| `graph` **obrigatório** | object | Grafo de origem. |

### `expand_extension` {#expand_extension}

**Inspecionar ou expandir uma extensão.** Valida um manifesto da API v1 e opcionalmente adiciona seus nodes a um grafo. Só leitura (não muda nada).

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `manifest` **obrigatório** | object | Manifesto da extensão. |
| `graph` | object | Grafo de destino. |
| `bindings` | object | Entradas associadas a índices de nodes. |
| `values` | object | Valores dos controles. |

### `generate_terrain` {#generate_terrain}

**Gerar terreno.** Gera montanhas e um PNG de 16 bits. Só leitura (não muda nada).

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `shading_width` | number | Largura da iluminação em metros. (0.001–100000000) |
| `ground` | number | Largura do terreno em metros, para encostas e pedras. (padrão: `2000`; 1–1000000) |
| `samples` | integer | Grade da prévia. (valores: `65`, `129`, `257`, `513`, `1025`, `2049`, `4097`; padrão: `129`) |
| `graph` | object | Grafo ordenado com nodes e output. Substitui o atalho de erosão. |
| `seed` | integer | Semente. (padrão: `42`; 0–999999) |
| `size` | integer | Largura em pixels. (valores: `257`, `513`, `1025`, `2049`, `4097`, `8193`; padrão: `513`) |
| `relief` | integer | Pico em metros. (padrão: `600`; 1–9000) |
| `roughness` | integer | Detalhes finos. (padrão: `60`; 0–100) |
| `erosion` | integer | Passos térmicos. (padrão: `4`; 0–30) |

### `checkpoint_erosion` {#checkpoint_erosion}

**Guardar estado hidráulico.** Congela a etapa atual da simulação. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `ground` | number | Largura do terreno em metros, para encostas e pedras. (padrão: `2000`; 1–1000000) |
| `graph` **obrigatório** | object | Grafo ordenado com nodes e output. Substitui o atalho de erosão. |
| `seed` | integer | Semente. (padrão: `42`; 0–999999) |
| `size` | integer | Largura em pixels. (valores: `257`, `513`, `1025`, `2049`, `4097`, `8193`; padrão: `513`) |
| `relief` | integer | Pico em metros. (padrão: `600`; 1–9000) |
| `roughness` | integer | Detalhes finos. (padrão: `60`; 0–100) |
| `erosion` | integer | Passos térmicos. (padrão: `4`; 0–30) |

### `color_ramps` {#color_ramps}

**Rampas de cor.** Rampas de cor de satélite: 256 cores cada (RGB em base64), com grupo e nomes. Só leitura (não muda nada).

Sem argumentos.

### `read_height_file` {#read_height_file}

**Ler arquivo de altura.** Lê alturas gravadas por outras ferramentas de terreno (.ter, .asc, .hgt, .tif, .exr, .r16, .raw, .r32, .png) para os campos de um node heightfile: imagem de 16 bits e, quando o arquivo informa, metros e largura. Uma grade que não é quadrada é cortada no meio. Só leitura (não muda nada).

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `file` | string | Caminho do arquivo. |
| `name` | string | Nome do arquivo, quando o conteúdo vai em data. |
| `data` | string | O conteúdo em base64, no lugar de file. |

### `find_address` {#find_address}

**Buscar endereço.** Busca manual pelo Nominatim. Sem automação. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `query` **obrigatório** | string | Local público ou endereço. |

### `extract_area` {#extract_area}

**Extrair região.** Consulta relevo e imagem de uma região limitada. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `south` **obrigatório** | number | Sul em graus. |
| `west` **obrigatório** | number | Oeste em graus. |
| `north` **obrigatório** | number | Norte em graus. |
| `east` **obrigatório** | number | Leste em graus. |
| `zoom` | integer | Zoom dos blocos (Terrarium até 15, MapTiler e OpenTopography 14, Copernicus 14, USGS 3DEP, AHN, IGN, NRW e Baviera 17). (padrão: `12`; 1–17) |
| `vectors` | boolean | Incluir geometria do OSM e city.json em metros locais. (padrão: `false`) |
| `land` | boolean | Também o que cobre o chão (água, areia, solo, rocha, neve, grama, arbustos, árvores, plantação, construções, área alagada), do ESA WorldCover. (padrão: `false`) |
| `forest_spacing` | integer | Grade florestal em metros (0 desliga, mínimo 8). (padrão: `0`; 0–100) |
| `photo_trees` | boolean | Com vetores e foto aérea: também colocar as árvores vistas na foto (estimativa, até 4000). (padrão: `false`) |
| `bare_ground` | boolean | Com vetores: tirar os morros falsos que prédios altos deixam no relevo medido de cima (Copernicus, e Terrarium onde a medição pegou os telhados). Modelos do solo limpo não mudam. (padrão: `true`) |
| `compare_relief` | boolean | Comparar outra fonte de relevo com o Terrarium na mesma região. relief_check nos metadados diz se elas destoam. (padrão: `true`) |
| `fallback` | boolean | Permitir private.coffee. (padrão: `true`) |
| `elevation` | string | Fonte do relevo. terrarium (mundo, ~30 m), usgs3dep (Estados Unidos, lidar de 1 a 10 m) , ahn (Países Baixos, lidar de 0,5 m) , ign (França, RGE ALTI de 1 a 5 m), nrw (Renânia do Norte-Vestfália, DGM1 de 1 m), bavaria (Baviera, DGM1 de 1 m, Terrarium além da fronteira) e copernicus (mundo, Copernicus DEM GLO-30, modelo de superfície, com copas e prédios) não precisam de chave; as outras usam uma chave salva (veja list_keys). custom:<id>: uma fonte que você adicionou (veja list_sources). (valores: `terrarium`, `copernicus`, `usgs3dep`, `ahn`, `ign`, `nrw`, `bavaria`, `maptiler`, `opentopography`; padrão: `terrarium`) |
| `elevation_fallbacks` | list of string | Fontes de relevo consultadas em ordem quando a principal falha; lista vazia significa nenhuma. elevation_failures nos metadados diz o que falhou. (padrão: `['terrarium', 'copernicus']`) |
| `imagery` | string | Fonte da imagem. eox (mundo, Sentinel-2 ~10 m, mosaico sem nuvens de 2016), sentinel2 (mundo, uma cena recente do Sentinel-2, ~10 m) e as fotos aéreas naip (Estados Unidos), pdok (Países Baixos), ign_ortho (França), nrw_dop (Renânia do Norte-Vestfália), bavaria_dop (Baviera) e geosampa (cidade de São Paulo, CC BY-SA: compartilhar igual), de 0,1 a 1 m, não precisam de chave (o Sentinel-2 completa além da fronteira); maptiler usa uma chave salva. custom:<id>: uma fonte que você adicionou (veja list_sources). (valores: `eox`, `sentinel2`, `naip`, `pdok`, `ign_ortho`, `nrw_dop`, `bavaria_dop`, `geosampa`, `maptiler`; padrão: `eox`) |
| `imagery_fallbacks` | list of string | Fontes de imagem consultadas em ordem quando a principal falha; lista vazia significa nenhuma. imagery_failures nos metadados diz o que falhou. (padrão: `['eox', 'sentinel2']`) |
| `imagery_detail` | integer | Níveis extras de zoom da imagem sobre o do relevo (cada um dobra o lado da textura). (padrão: `0`; 0–3) |
| `buildings` | string | Fonte dos prédios com vetores. osm+overture acrescenta prédios do Overture Maps que faltam no OSM (sem chave) e completa alturas e telhados. (valores: `osm`, `osm+overture`; padrão: `osm`) |
| `vector_sources` | list of string | Fontes dos prédios, ruas, água e uso do solo com vetores, em ordem: cada uma só é usada quando as anteriores falham; um id só significa sem reserva. osm: Overpass e depois a API do OSM. overture: GeoParquet do Overture Maps lido com DuckDB (sem chave; sem número de faixas). (padrão: `['osm', 'overture']`) |

### `plan_region` {#plan_region}

**Planejar região grande.** O que uma área grande vai exigir antes de começar: amostras, pedaços, download, disco e tempo, e os blocos da Unity que combinam com ela. Nada é baixado. Só leitura (não muda nada).

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `south` **obrigatório** | number | Sul em graus. |
| `west` **obrigatório** | number | Oeste em graus. |
| `north` **obrigatório** | number | Norte em graus. |
| `east` **obrigatório** | number | Leste em graus. |
| `spacing` | number | Metros entre as amostras, no máximo. É usado o zoom do mapa que dá isso ou mais fino. (padrão: `20`; 0.25–1000) |
| `elevation` | string | Fonte do relevo, como em extract_area. O Terrarium completa os pedaços que ela não alcança. custom:<id>: uma fonte que você adicionou (veja list_sources). (valores: `terrarium`, `copernicus`, `usgs3dep`, `ahn`, `ign`, `nrw`, `bavaria`, `maptiler`, `opentopography`; padrão: `terrarium`) |
| `imagery` | string | Fonte da imagem, como em extract_area. O eox completa os pedaços que ela não alcança. custom:<id>: uma fonte que você adicionou (veja list_sources). (valores: `eox`, `sentinel2`, `naip`, `pdok`, `ign_ortho`, `nrw_dop`, `bavaria_dop`, `geosampa`, `maptiler`; padrão: `eox`) |
| `imagery_detail` | integer | Níveis extras de zoom da imagem sobre o do relevo (cada um dobra o lado da textura). (padrão: `0`; 0–3) |
| `content` | string | O que vem sobre o relevo: none (nada); highways (rodovias); arterials (também as vias primárias); main_roads (de rodovia a terciária); streets (todas as ruas, sem as de serviço de estacionamentos e becos); roads (todas as ruas); everything (também prédios, água e uso do solo). (valores: `none`, `highways`, `arterials`, `main_roads`, `streets`, `roads`, `everything`; padrão: `main_roads`) |
| `min_road_width` | number | Ruas mais estreitas que isto, em metros, ficam de fora. A maioria não tem largura no mapa: a dela é estimada pelas faixas ou pela classe. Zero mantém todas. (padrão: `0`; 0–30) |
| `at_once` | integer | Pedaços pedidos ao mesmo tempo, de relevo, imagem e ruas (ruas: no máximo 12). Mais é mais rápido, mas pode trazer mais erros. (padrão: `5`; 1–50) |

### `import_region` {#import_region}

**Importar região grande.** Traz uma área de dezenas de quilômetros em pedaços, com até 65.537 amostras por lado, e guarda na pasta do app. Depois de uma falha ou de um cancelamento, o mesmo pedido continua de onde parou. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `south` **obrigatório** | number | Sul em graus. |
| `west` **obrigatório** | number | Oeste em graus. |
| `north` **obrigatório** | number | Norte em graus. |
| `east` **obrigatório** | number | Leste em graus. |
| `spacing` | number | Metros entre as amostras, no máximo. É usado o zoom do mapa que dá isso ou mais fino. (padrão: `20`; 0.25–1000) |
| `elevation` | string | Fonte do relevo, como em extract_area. O Terrarium completa os pedaços que ela não alcança. custom:<id>: uma fonte que você adicionou (veja list_sources). (valores: `terrarium`, `copernicus`, `usgs3dep`, `ahn`, `ign`, `nrw`, `bavaria`, `maptiler`, `opentopography`; padrão: `terrarium`) |
| `imagery` | string | Fonte da imagem, como em extract_area. O eox completa os pedaços que ela não alcança. custom:<id>: uma fonte que você adicionou (veja list_sources). (valores: `eox`, `sentinel2`, `naip`, `pdok`, `ign_ortho`, `nrw_dop`, `bavaria_dop`, `geosampa`, `maptiler`; padrão: `eox`) |
| `imagery_detail` | integer | Níveis extras de zoom da imagem sobre o do relevo (cada um dobra o lado da textura). (padrão: `0`; 0–3) |
| `content` | string | O que vem sobre o relevo: none (nada); highways (rodovias); arterials (também as vias primárias); main_roads (de rodovia a terciária); streets (todas as ruas, sem as de serviço de estacionamentos e becos); roads (todas as ruas); everything (também prédios, água e uso do solo). (valores: `none`, `highways`, `arterials`, `main_roads`, `streets`, `roads`, `everything`; padrão: `main_roads`) |
| `min_road_width` | number | Ruas mais estreitas que isto, em metros, ficam de fora. A maioria não tem largura no mapa: a dela é estimada pelas faixas ou pela classe. Zero mantém todas. (padrão: `0`; 0–30) |
| `at_once` | integer | Pedaços pedidos ao mesmo tempo, de relevo, imagem e ruas (ruas: no máximo 12). Mais é mais rápido, mas pode trazer mais erros. (padrão: `5`; 1–50) |
| `name` | string | Nome da região. (padrão: `Region`) |
| `vector_sources` | list of string | Fontes de ruas e prédios, em ordem. osm só é consultado para everything em até 4 células de 0,1 grau: os servidores públicos dele não são para listas longas. (padrão: `['overture', 'osm']`) |
| `tries` | integer | Vezes que um pedaço é pedido antes de contar como falha. Muitas tentativas podem fazer o provedor dos dados bloquear o IP por um tempo. (padrão: `3`; 1–20) |
| `confirmed` | boolean | Continuar mesmo que as ruas exijam mais de 64 consultas a um servidor público. plan_region diz quantas (cells) e quanto demora (cells_seconds). Pergunte antes à pessoa. (padrão: `false`) |

### `list_regions` {#list_regions}

**Regiões grandes.** Regiões na pasta do app: tamanho em disco, progresso e o que falhou. Só leitura (não muda nada).

Sem argumentos.

### `read_region` {#read_region}

**Ler região.** Uma região completa reduzida a uma imagem de alturas e uma foto, para um node de altura ou uma prévia. Só leitura (não muda nada).

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `region` **obrigatório** | string | Id da região em list_regions. |
| `side` | integer | Amostras por lado. (valores: `257`, `513`, `1025`, `2049`; padrão: `1025`) |
| `land` | boolean | Também o que cobre o chão (água, areia, solo, rocha, neve, grama, arbustos, árvores, plantação, construções, área alagada), do ESA WorldCover. (padrão: `false`) |

### `export_region` {#export_region}

**Exportar região para a Unity.** Blocos da Unity direto das amostras medidas de uma região, com as ruas dela, um bloco por vez na memória. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `region` **obrigatório** | string | Id da região em list_regions. |
| `tiles` | integer | Blocos Unity por eixo. Zero usa a sugestão. (valores: `0`, `1`, `2`, `4`, `8`, `16`; padrão: `0`) |
| `tile_resolution` | integer | Amostras por lado de cada bloco Unity. Zero seleciona automaticamente. (valores: `0`, `33`, `65`, `129`, `257`, `513`, `1025`, `2049`, `4097`; padrão: `0`) |
| `packed` | boolean | Um ZIP. Desligado: uma pasta, que não precisa ser descompactada. (padrão: `true`) |
| `land` | boolean | Também o que cobre o chão (água, areia, solo, rocha, neve, grama, arbustos, árvores, plantação, construções, área alagada), do ESA WorldCover. (padrão: `true`) |
| `out` | string | Pasta do pacote. Padrão: exports, dentro da região. |

### `delete_region` {#delete_region}

**Apagar região.** Apaga uma região e os pacotes dela da pasta do app. Os projetos feitos com ela continuam. Remove dados: confirme com o usuário antes.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `region` **obrigatório** | string | Id da região em list_regions. |

### `area_sources` {#area_sources}

**Fontes para uma região.** Fontes de relevo e imagem, quais não podem cobrir a região (sem rede: caixas dos países), o zoom máximo e se precisam de chave e se ela está salva. Só leitura (não muda nada).

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `south` **obrigatório** | number | Sul em graus. |
| `west` **obrigatório** | number | Oeste em graus. |
| `north` **obrigatório** | number | Norte em graus. |
| `east` **obrigatório** | number | Leste em graus. |

### `land_area` {#land_area}

**Terra em uma região.** Quantos km² de uma região são terra e quantos são água, medidos no ESA WorldCover (10 m) antes de importar. Só leitura (não muda nada).

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `south` **obrigatório** | number | Sul em graus. |
| `west` **obrigatório** | number | Oeste em graus. |
| `north` **obrigatório** | number | Norte em graus. |
| `east` **obrigatório** | number | Leste em graus. |

### `build_terrain` {#build_terrain}

**Gerar pacote do terreno.** Exporta a saída selecionada do grafo em ZIP. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `project` **obrigatório** | string | Projeto: o nome dele na pasta do app (projects/ ou samples/), a pasta dele ou o arquivo do documento (*.ymirland). Caminhos relativos partem da pasta do app. |
| `profile` | string | Perfil. (valores: `draft`, `full`; padrão: `full`) |
| `target` | string | Pacote para engine. (valores: `generic`, `unreal`, `houdini`, `both`; padrão: `generic`) |
| `tile_resolution` | integer | Amostras por lado de cada bloco Unity. Zero seleciona automaticamente. (valores: `0`, `33`, `65`, `129`, `257`, `513`, `1025`, `2049`, `4097`; padrão: `0`) |
| `detail` | integer | Detalhe procedural nas grades Unity refinadas (%). (padrão: `0`; 0–100) |
| `tiles` | integer | Blocos Unity por eixo. Zero desativa. (valores: `0`, `1`, `2`, `4`, `8`, `16`; padrão: `0`) |
| `vertical` | integer | Semiamplitude vertical em metros. (padrão: `2048`; 1–100000) |
| `formats` | list of string | Mais arquivos: exr e tiff (alturas e máscaras em 32 bits), glb (malha com o material). |
| `tolerance` | number | Meta de erro da malha em metros. Zero mantém a grade uniforme. (padrão: `0`; 0–10000) |
| `width` | number | Largura em metros. (padrão: `2000`; 1–1000000) |
| `extent` | list of number | Frações de esquerda, topo e lado. |

### `estimate_build` {#estimate_build}

**Estimar memória da exportação.** Prevê o pico de memória do processo em bytes. Só leitura (não muda nada).

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `ground` | number | Largura do terreno em metros, para encostas e pedras. (padrão: `2000`; 1–1000000) |
| `graph` | object | Grafo ordenado com nodes e output. Substitui o atalho de erosão. |
| `seed` | integer | Semente. (padrão: `42`; 0–999999) |
| `size` | integer | Largura em pixels. (valores: `257`, `513`, `1025`, `2049`, `4097`, `8193`; padrão: `513`) |
| `relief` | integer | Pico em metros. (padrão: `600`; 1–9000) |
| `roughness` | integer | Detalhes finos. (padrão: `60`; 0–100) |
| `erosion` | integer | Passos térmicos. (padrão: `4`; 0–30) |
| `profile` | string | Perfil. (valores: `draft`, `full`; padrão: `full`) |
| `target` | string | Pacote para engine. (valores: `generic`, `unreal`, `houdini`, `both`; padrão: `generic`) |
| `tile_resolution` | integer | Amostras por lado de cada bloco Unity. Zero seleciona automaticamente. (valores: `0`, `33`, `65`, `129`, `257`, `513`, `1025`, `2049`, `4097`; padrão: `0`) |
| `detail` | integer | Detalhe procedural nas grades Unity refinadas (%). (padrão: `0`; 0–100) |
| `tiles` | integer | Blocos Unity por eixo. Zero desativa. (valores: `0`, `1`, `2`, `4`, `8`, `16`; padrão: `0`) |
| `vertical` | integer | Semiamplitude vertical em metros. (padrão: `2048`; 1–100000) |
| `formats` | list of string | Mais arquivos: exr e tiff (alturas e máscaras em 32 bits), glb (malha com o material). |
| `tolerance` | number | Meta de erro da malha em metros. Zero mantém a grade uniforme. (padrão: `0`; 0–10000) |
| `width` | number | Largura em metros. (padrão: `2000`; 1–1000000) |
| `extent` | list of number | Frações de esquerda, topo e lado. |

### `enqueue_build` {#enqueue_build}

**Adicionar à fila.** Enfileira o projeto salvo com suas configurações. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `project` **obrigatório** | string | Projeto: o nome dele na pasta do app (projects/ ou samples/), a pasta dele ou o arquivo do documento (*.ymirland). Caminhos relativos partem da pasta do app. |
| `profile` | string | Perfil. (valores: `draft`, `full`; padrão: `full`) |
| `target` | string | Pacote para engine. (valores: `generic`, `unreal`, `houdini`, `both`; padrão: `generic`) |
| `tile_resolution` | integer | Amostras por lado de cada bloco Unity. Zero seleciona automaticamente. (valores: `0`, `33`, `65`, `129`, `257`, `513`, `1025`, `2049`, `4097`; padrão: `0`) |
| `detail` | integer | Detalhe procedural nas grades Unity refinadas (%). (padrão: `0`; 0–100) |
| `tiles` | integer | Blocos Unity por eixo. Zero desativa. (valores: `0`, `1`, `2`, `4`, `8`, `16`; padrão: `0`) |
| `vertical` | integer | Semiamplitude vertical em metros. (padrão: `2048`; 1–100000) |
| `formats` | list of string | Mais arquivos: exr e tiff (alturas e máscaras em 32 bits), glb (malha com o material). |
| `tolerance` | number | Meta de erro da malha em metros. Zero mantém a grade uniforme. (padrão: `0`; 0–10000) |
| `width` | number | Largura em metros. (padrão: `2000`; 1–1000000) |
| `extent` | list of number | Frações de esquerda, topo e lado. |

### `process_build` {#process_build}

**Executar ou cancelar exportação.** Reserva uma tarefa pendente pelo ID. Cancelar remove somente essa entrada. Muda arquivos.

| Argumento | Tipo | Descrição |
| --- | --- | --- |
| `project` **obrigatório** | string | Projeto: o nome dele na pasta do app (projects/ ou samples/), a pasta dele ou o arquivo do documento (*.ymirland). Caminhos relativos partem da pasta do app. |
| `job` **obrigatório** | string | Identificador na fila. |
| `action` | string | Ação. (valores: `run`, `cancel`; padrão: `run`) |
