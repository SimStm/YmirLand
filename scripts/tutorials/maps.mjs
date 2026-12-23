// The two map tutorials: a real place as terrain, and a neighbourhood taken into Unity. They need the internet; every
// source is open and asks for no key (USGS 3DEP, NAIP, OpenStreetMap), and its credits stay on the picture.
import { join } from "node:path";
import { ROOT, sleep } from "./driver.mjs";

const DAY = { sky: "day", light: 300, angle: 48, ambient: 90, exposure: 150, samples: 513 };
const CLIPS = join(ROOT, "out", "TutorialCity", "Clips");

async function place(t, query, side) {
  const a = t.app;
  await a.click("[data-address]");
  await a.type(query, 40);
  await a.key("Enter");
  t.mark("wait");
  await a.until("!!document.querySelector('[data-place]')", 30000);
  t.mark("act");
  await a.click("[data-place]");
  await t.pick("[data-area-side]", side);
  await t.hold(1500);
}
async function sources(t) {
  await t.pick("[data-elevation]", "usgs3dep");
  await t.pick("[data-imagery]", "naip");
  await sleep(300);
}
async function download(t, seconds = 240) {
  const a = t.app;
  await a.click("[data-extract]");
  t.mark("wait");
  await a.until("!!document.querySelector('[data-area-ready],[data-map-error]')", seconds * 1000);
  const failed = await a.eval("document.querySelector('[data-map-error]')?.textContent ?? ''");
  if (failed) throw new Error(failed);
  await sleep(1200);
  t.mark("act");
}

/** "New project" asks for a name first; the place's name is already there. */
async function newProject(t) {
  const a = t.app;
  await a.click('[data-use-area="project"]');
  await a.until("!!document.querySelector('[data-ask=ok]')", 10000);
  await sleep(700);
  await a.click("[data-ask=ok]");
  t.mark("wait");
  await a.until("window.__app.doc.graph?.nodes.some(n=>n.credits)", 60000);
  await a.ready();
  t.mark("act");
}

export const map = {
  view: DAY,
  title: { en: "A real place as terrain", pt: "Um lugar real como terreno" },
  sub: { en: "Measured relief, aerial photo, streets and buildings", pt: "Relevo medido, foto aérea, ruas e prédios" },
  steps: [
    [{ en: "Open {realMap}, type a place and press Enter. Here: Telluride, a town between mountains.", pt: "Abra {realMap}, digite um lugar e aperte Enter. Aqui: Telluride, uma cidade entre montanhas." }, async (t) => { await t.app.click("[data-area=map]"); await sleep(900); await place(t, "Telluride, Colorado", 4000); }],
    [{ en: "The rectangle is the area: 4 km a side. Drag it or its corners to change it.", pt: "O retângulo é a área: 4 km de lado. Arraste o retângulo ou os cantos para mudar." }, (t) => t.hold(2600)],
    [{ en: "Choose the sources. In the United States: USGS relief and NAIP aerial photo, both free and without a key.", pt: "Escolha as fontes. Nos Estados Unidos: relevo do USGS e foto aérea NAIP, livres e sem chave." }, sources],
    [{ en: "Turn on {includeVectors} for streets, buildings and water from OpenStreetMap.", pt: "Ligue {includeVectors} para trazer ruas, prédios e água do OpenStreetMap." }, async (t) => { if (!(await t.app.eval("document.querySelector('[data-vectors]').checked"))) await t.app.click("[data-vectors]"); await sleep(300); }],
    [{ en: "Click {getArea}. The app shows each stage; it takes from seconds to a few minutes.", pt: "Clique em {getArea}. O app mostra cada etapa; leva de segundos a poucos minutos." }, (t) => download(t)],
    [{ en: "Check the picture: blue marks buildings, gold marks streets, green marks land use.", pt: "Confira a imagem: azul marca prédios, dourado marca ruas, verde marca o uso do solo." }, (t) => t.hold(3000)],
    [{ en: "“3D” shows the same area as relief, at its real scale.", pt: "“3D” mostra a mesma área em relevo, na escala real." }, async (t) => { await t.app.click('[data-area-view="3d"]'); t.mark("wait"); await sleep(1800); t.mark("act"); await t.hold(2200); }],
    [{ en: "{useNewProject} turns it into nodes. Everything you know about terrains works on it.", pt: "{useNewProject} transforma a área em nodes. Tudo o que vale para terrenos vale aqui." }, async (t) => { await newProject(t); }],
    [{ en: "For example, winter: add {snowfieldYL} on the real mountains and take its {pick_snow} mask.", pt: "Por exemplo, inverno: adicione {snowfieldYL} sobre as montanhas reais e pegue a máscara {pick_snow}." }, async (t) => { await t.add("snowfieldYL", { amount: 60, a: 0, set: { line: 45 } }); await t.tap(3, "snow"); }],
    [{ en: "Lay a snow colour over the photo through that mask and connect both to {surfaceYL}.", pt: "Ponha uma cor de neve sobre a foto usando essa máscara e conecte tudo em {surfaceYL}." }, async (t) => { await t.add("rampYL", { amount: 15, a: 3, set: { ramp: "ice-cap" } }); await t.add("layerYL", { amount: 100, a: 1, b: 5, mask: 4 }); await t.select(2); await t.links(2, { a: 3, b: 6 }); await t.ready(); }],
    [{ en: "Look around. The credits of the sources stay on the picture and in every export.", pt: "Olhe em volta. Os créditos das fontes ficam na imagem e em toda exportação." }, async (t) => { await t.quality(1025); await t.show(6000); }],
  ],
};

export const unity = {
  view: DAY,
  title: { en: "From the map to Unity", pt: "Do mapa para a Unity" },
  sub: { en: "Terrain, streets, buildings and trees of a real neighbourhood", pt: "Terreno, ruas, prédios e árvores de um bairro real" },
  steps: [
    [{ en: "In {realMap}, find a neighbourhood. Here: Russian Hill, in San Francisco, 1 km a side.", pt: "Em {realMap}, ache um bairro. Aqui: Russian Hill, em San Francisco, 1 km de lado." }, async (t) => { await t.app.click("[data-area=map]"); await sleep(900); await place(t, "Russian Hill, San Francisco", 1000); }],
    [{ en: "USGS relief, NAIP photo at double detail, {includeVectors} and {photoTrees}.", pt: "Relevo do USGS, foto NAIP com o dobro do detalhe, {includeVectors} e {photoTrees}." }, async (t) => { await sources(t); await t.pick("[data-imagery-detail]", 1); for (const s of ["[data-vectors]", "[data-photo-trees]"]) if (!(await t.app.eval(`document.querySelector('${s}').checked`))) await t.app.click(s); }],
    [{ en: "Click {getArea} and check streets and buildings over the photo.", pt: "Clique em {getArea} e confira ruas e prédios sobre a foto." }, async (t) => { await download(t); await t.hold(2500); }],
    [{ en: "Save city.json: it carries streets, buildings and trees. Then {useNewProject}.", pt: "Salve o city.json: ele leva ruas, prédios e árvores. Depois, {useNewProject}." }, async (t) => { await t.app.click("[data-city]"); await sleep(700); await newProject(t); }],
    [{ en: "In the Output tab, choose 2 × 2 Unity Terrains and click {export}.", pt: "Na aba Saída, escolha 2 × 2 Terrains da Unity e clique em {export}." }, async (t) => { await t.tab("output"); await t.pick("[data-tiles]", 2); await t.app.click('[data-tb="export"]'); t.mark("wait"); await t.app.until("!!document.querySelector('[data-toast]')", 90000); await sleep(600); t.mark("act"); await t.hold(1800); }],
    [{ en: "In Unity, install the package from the ZIP and use Tools → YmirLand → Import Terrain Grid.", pt: "Na Unity, instale o pacote que vem no ZIP e use Tools → YmirLand → Import Terrain Grid." }, (t) => t.film(join(CLIPS, "terrain.mp4"))],
    [{ en: "Import Road Splines reads city.json: simple road meshes that follow the ground.", pt: "Import Road Splines lê o city.json: malhas de ruas simples que acompanham o terreno." }, (t) => t.film(join(CLIPS, "roads.mp4"))],
    [{ en: "Import Modular Buildings raises each footprint with doors, windows and roofs.", pt: "Import Modular Buildings levanta cada construção com portas, janelas e telhados." }, (t) => t.film(join(CLIPS, "buildings.mp4"))],
    [{ en: "Import Vegetation plants your trees. These come from AskrGarden.", pt: "Import Vegetation planta as suas árvores. Estas vieram do AskrGarden." }, (t) => t.film(join(CLIPS, "trees.mp4"))],
    [{ en: "The real neighbourhood at street level. Rendered in Unity 6.", pt: "O bairro real, na altura da rua. Imagens feitas na Unity 6." }, (t) => t.film(join(CLIPS, "street.mp4"))],
  ],
};
