"""Run after smoke_graphs.py and docs_screenshots.mjs --interaction and --gallery."""
import json
from pathlib import Path

folder = Path("out/visual")
items = [["mountains","Serra"],["rewire","Conexões"],["properties","Propriedades"],["quality","Qualidade"],["stats","Estatísticas"],["turntable","Giro da câmera"],["export","Exportar"],["islandsPreset","Ilhas"],["search","Busca"],["notes","Notas"],["ridges","Cristas"],["mountain","Montanha"],["crater","Cratera"],["mesa","Chapada"],["dunes","Dunas"],["canyon","Cânion"],["volcano","Vulcão"],["islands","Arquipélago"],["noise","Ruído"],["heightfile","Mapa de altura"],["thermal","Térmica"],["terraces","Terraços"],["invert","Inverter"],["mix","Misturar"],["addHeight","Somar"],["maximum","Máximo"],["subtract","Subtrair"],["smoothYL","Suavizar"],["warpYL","Distorcer"],["rotateYL","Girar"],["mirrorYL","Espelhar"],["scaleYL","Relevo"],["snowYL","Neve"],["waterYL","Lago"],["rainYL","Erosão pluvial"],["altitudeYL","Por altitude"],["slopeYL","Por inclinação"],["curvatureYL","Curvatura"],["flowYL","Drenagem"],["shoreYL","Margens"],["maskFile","Máscara de arquivo"],["reverseYL","Negar máscara"],["maskMix","Multiplicar máscaras"],["textureFile","Textura"],["colorYL","Gradiente"],["normalYL","Normais"],["blendYL","Mesclar texturas"],["surfaceYL","Superfície"],["pathYL","Traçado"],["roadYL","Estrada"],["brushYL","Pintar relevo"],["rocksYL","Rochas"],["moveYL","Transladar"],["strataYL","Estratos"],["contourYL","Curvas de nível"],["wetYL","Cor da água"],["wearYL","Desgaste"],["paletteYL","Paleta da imagem"],["gradeYL","Correção de cor"],["aoYL","Oclusão"],["biomeYL","Habitat"],["riverYL","Canais de rio"],["debrisYL","Depósitos"],["sandYL","Areia ao vento"],["portalYL","Portal"],["repeatYL","Repetir filtro"],["switchYL","Condição"],["logicYL","Lógica"],["combineYL","Mistura tripla"],["cacheYL","Congelar"],["slopeRock","Pedra exposta"],["lutYL","Paleta de bioma"],["maskPaint","Pincel"]]
items.extend([["hydroYL", "Erosão hidráulica"], ["floodYL", "Inundação"], ["depthYL", "Profundidade da água"], ["sedimentYL", "Sedimento suspenso"], ["pigmentYL", "Pigmento no fluxo"], ["talusYL", "Deslizamento"], ["iceYL", "Vale glacial"], ["snowDepthYL", "Espessura da neve"], ["forestYL", "Colonização vegetal"], ["ecologyYL", "Competição de espécies"], ["runoffYL", "Vazão acumulada"], ["streamYL", "Leito fluvial"]])
items.extend([["glacierYL","Geleira e mar"],["floesYL","Placas de gelo"],["polarYL","Paleta polar"]])
items.append(["modelYL","Modelo OBJ"])
items.extend([["stackYL","Pilha de filtros"],["receiveYL","Portais e grupos"]])
items.extend([["transferYL","Transpor relevo"],["swatchYL","Paleta em luz linear"]])
items.append(['mineralYL','Material aluvial'])
template = """<!doctype html><html lang="pt-BR"><meta charset=utf-8><title>YmirLand · Testes visuais</title><style>body{background:#111820;color:#e5f1ff;font:15px system-ui;max-width:1600px;margin:auto;padding:12px}nav{display:flex;gap:8px;align-items:center;margin:6px 0 12px;flex-wrap:wrap}button,select{background:#1c3041;color:#eef7ff;border:1px solid #396079;padding:7px 10px;border-radius:6px;cursor:pointer}b{color:#60caf7;margin-right:auto}img{display:block;width:100%;border-radius:6px}small{color:#abc4d2}</style><nav><b>YmirLand</b><small id="pos"></small><button onclick="move(-1)">←</button><select id="sel" onchange="show()"></select><button onclick="move(1)">→</button></nav><a id="full" target="_blank"><img id="shot"></a><script>let items=__ITEMS__;const sel=document.querySelector('#sel');items.forEach(([key,name])=>sel.add(new Option(name,key)));function show(){document.querySelector('#pos').textContent=(sel.selectedIndex+1)+' / '+items.length;document.querySelector('#shot').src=sel.value+'.png';document.querySelector('#full').href=sel.value+'.png'}function move(i){sel.selectedIndex=(sel.selectedIndex+i+items.length)%items.length;show()}document.onkeydown=e=>{if(e.target===sel)return;if(e.key==='ArrowRight')move(1);if(e.key==='ArrowLeft')move(-1)};show()</script></html>"""
if __name__ == "__main__":
    assert {key for key, _ in items[10:]} == set(json.loads((folder/"fixtures.json").read_text()))
    items.extend([["groups","Grupos aninhados"],["reorder","Pilha reordenada"]])
    items.extend([["versions","Histórico de versões"],["reports","Relatórios de exportação"]])
    items.extend([["queue","Fila de exportação"],["finished","Exportações concluídas"]])
    items.append(["polarPreset","Cena polar"])
    if (folder/"refinedUnity.png").exists():
        items.append(["refinedUnity","Unity · grade 4097"])
    items.append(["extensionAuthor","Criar extensão"])
    items.extend([["extension","Extensão Fjord Strata"],["extensionRemoved","Grafo sem a extensão"]])
    items.append(["refinedTiles","Detalhe por bloco"])
    items.append(["unityTiles","Blocos para Unity"])
    if (folder/"unityGrid.png").exists() and (folder/"unitySplit.png").exists():
        items.extend([["unityGrid","Unity · grade conectada"],["unitySplit","Unity · blocos afastados para inspeção"]])
    items.append(["engines","Unreal e Houdini"])
    items.append(["adaptive","Malha adaptativa"])
    items.extend([["erosionSaved","Erosão · etapa guardada"],["erosionResume","Erosão · continuação"]])
    items.extend([["photo8k","Prévia 8K"],["photoDetail","Prévia em escala real"]])
    items.extend([["cliff","Penhasco · 2.7D"],["cliffSide","Penhasco · perfil"]])
    items.extend([["library","Meus terrenos"],["libraryApplied","Coleção · preset restaurado"]])
    items.extend([["world","Grade de mundo"],["worldEast","Célula vizinha a leste"]])
    if (folder/"worldUnity.png").exists():
        items.append(["worldUnity","Unity · três regiões conectadas"])
    if (folder/"realCity.png").exists():
        items.append(["realCity","Unity · área real de Berlim com OSM, prédios, ruas e floresta"])
    if (folder/"worldCompare.png").exists():
        items.append(["worldCompare","Prévia 1:1 e Unity com a mesma câmera e luz"])
    items.extend([["lightMesh","Luz da malha"],["lightGrid","Luz na grade completa"],["alluvial","Erosão e depósitos"]])
    if (folder/"alluvialUnity.png").exists():
        items.append(["alluvialUnity","Unity · material aluvial"])
    items.extend([["broad","Erosão em duas escalas"],["hydroSync","Sincronizar mapas"]])
    items.extend([["lodFar","Detalhe por distância · geral"],["lodNear","Detalhe por distância · aproximação"]])
    items.append(["city","Cidade · vetores sintéticos"])
    if (folder/"cityUnity.png").exists():
        items.append(["cityUnity","Unity · volumetria e pátio"])
    if (folder/"roadsUnity.png").exists():
        items.append(["roadsUnity","Unity · vias com Splines"])
    if (folder/"roadPbr.png").exists():
        items.extend([["roadPbr","Unity · quatro pisos"],["roadDetail","Unity · cruzamento"]])
    if (folder/"oakUnity.png").exists():
        items.extend([["oakUnity","Unity · carvalho do AskrGarden"],["treesUnity","Unity · implantação de árvores"]])
    if (folder/"modularCity.png").exists():
        items.extend([["modularCity","Unity · sete estilos"],["modularOffice","Unity · fachada comercial"]])
    if (folder/"roofCity.png").exists():
        items.extend([["roofCity","Unity · coberturas"],["roofDetail","Unity · casa de duas águas"]])
    if (folder/"pbrCity.png").exists():
        items.extend([["pbrCity","Unity · cidade PBR"],["pbrHouse","Unity · acabamento PBR"]])
    if (folder/"forestUnity.png").exists():
        items.append(["forestUnity","Unity · preenchimento de floresta"])
    items.append(["parameters","Variáveis e resolução"])
    if (folder/"geograph.png").exists():
        items.extend([["map","Mapa real · Rio de Janeiro"],["selection","Seleção da região"],["geograph","Terreno importado · Rio de Janeiro"]])
    for key, _ in items:
        assert (folder/(key+".png")).stat().st_size > 10000, key
    (folder/"index.html").write_text(template.replace("__ITEMS__",json.dumps(items)),encoding="utf8")
    print(len(items),"screenshots")
