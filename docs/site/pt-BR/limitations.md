# Limitações

O que o YmirLand não faz, para você saber antes de planejar em cima dele. Mantenha esta página honesta conforme o app
cresce.

## Só local {#local}

O servidor de páginas escuta só em `127.0.0.1`. O servidor MCP por HTTP escuta em `127.0.0.1` por padrão; para escutar
em outro endereço ele exige um token (`--token`), e mesmo assim não tem TLS: coloque-o atrás de um proxy confiável.

## Uma janela por pasta do app {#one-window}

Duas janelas (ou uma janela e um comando) que salvam o mesmo projeto ao mesmo tempo não juntam as mudanças: vale o
último salvamento. Projetos são arquivos comuns, então guarde-os no Git ou em outro backup se forem importantes.

## Outros apps do Forge {#apps}

O YmirLand chama outros apps do Forge como programas separados. Um app que ainda não responde a `manifest` (o contrato
de apps do Forge) é encontrado mesmo assim e pode ser chamado com argumentos crus (`argv`), mas as features dele não
aparecem na lista ([Outros apps do Forge](apps/index.md)).

## Terreno {#example}

Até 64 nodes, 1025 pixels por lado acima de 20 nodes ou 2049 pixels por lado e 16 pares de blocos por região. A seleção de mapa é temporária. Se o Overpass falhar, o ZIP contém apenas os rasters e os metadados.
