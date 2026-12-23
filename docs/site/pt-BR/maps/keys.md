# Fontes com chave de API

Provedores opcionais acrescentam dados quando você tem conta neles. Todo o resto do YmirLand funciona sem isso.

## TL;DR

1. Abra **Preferências → Chaves de API**.
2. Cole a chave do provedor.
3. Clique em **Testar e salvar**. Uma chave recusada não é salva.
4. Escolha o provedor em **Mapa real**.

## Usar fontes opcionais com chave de API {#keys}

A extração de mapas reais funciona sem chave: relevo Terrarium, imagem Sentinel-2 e vetores do OpenStreetMap. Provedores opcionais trazem dados mais nítidos quando você tem conta neles.

1. Abra **Preferências → Chaves de API**. Cada linha mostra o que o provedor acrescenta (relevo, imagem ou texturas), se há chave salva e o último teste.
2. Cole a chave e escolha **Testar e salvar**. O YmirLand consulta o provedor antes; chave recusada não é salva. **Testar** repete a verificação depois e **Remover** esquece a chave.
3. Em **Mapa real**, escolha **Relevo** (MapTiler ou OpenTopography COP30) e **Imagem** (MapTiler Satellite). **Detalhe da imagem** de ×2 a ×8 busca a imagem em zooms mais profundos, então a textura fica mais nítida que a grade de alturas. Até 64 blocos de imagem por extração.

![Preferências, aba Chaves de API](/images/ui/prefs-keys.webp)

No Windows a chave fica protegida para o seu usuário (DPAPI) em `config/keys.json`, dentro da pasta do app; no macOS e no Linux só o seu usuário consegue ler esse arquivo. Ela nunca é mostrada de volta, nem na CLI nem nas ferramentas MCP: elas veem só os quatro últimos caracteres. Uma variável como `YMIRLAND_KEY_MAPTILER` vale mais que a chave salva e nunca é gravada. Cada extração lista as fontes no `metadata.json` (`sources`, `credits`). Provedores com chave têm termos próprios: leia antes de publicar um jogo ou mapa que use os dados deles. Os termos do MapTiler Cloud (lidos em 2026-12-22) proíbem exportar o conteúdo dos mapas sem acordo por escrito e limitam o plano grátis a uso não comercial.

Com uma chave do OpenRouter, `ymirland-cli generate-texture road_cobblestone --subject "paralelepípedo de granito cinza, molhado"` (ou a ferramenta MCP `generate_texture`) pede o material a um modelo de imagem, deixa a textura sem emendas e grava `textures/road_cobblestone/albedo.png` e `normal.png` na pasta do app. Copie essa pasta para o lado do city.json e o importador da Unity passa a usá-la. Cada chamada é cobrada na sua conta do OpenRouter.

## Veja também

- [Fontes de mapa](sources.md)
- [Adicionar a sua fonte de mapa](own-sources.md)
