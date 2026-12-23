// The four terrain tutorials. A caption names controls as {key}: the word the app shows in the language of the video.
const NATURAL = { style: "natural" };

/** A new project opens with Ridges and Thermal; the tutorials start from one landform. */
async function clean(t) {
  await t.select(1);
  await t.app.key("Delete");
  await t.app.until("window.__app.doc.graph.nodes.length===1", 8000);
  await t.ready();
}
/** Starts from another landform instead of Ridges. */
async function base(t, op, o) {
  await clean(t);
  await t.add(op, o);
  await t.select(0);
  await t.app.key("Delete");
  await t.app.until("window.__app.doc.graph.nodes.length===1", 8000);
  await t.ready();
}
const DAY = { sky: "day", light: 215, angle: 42, ambient: 90, exposure: 150, samples: 513 };

export const mountains = {
  view: DAY,
  title: { en: "Mountain terrain", pt: "Terreno montanhoso" },
  sub: { en: "Rivers and glaciers carve the range; forest, rock and snow dress it", pt: "Rios e geleiras esculpem a serra; floresta, rocha e neve dão a cor" },
  steps: [
    [{ en: "Start with {noise} at 5: a few large masses, without detail. The erosion will draw the ridges.", pt: "Comece com {noise} em 5: poucas massas grandes, sem detalhe. Quem desenha as cristas é a erosão." }, (t) => base(t, "noise", { amount: 5 })],
    [{ en: "In the Terrain tab, try another {seed} until you like the peak. This is 33.", pt: "Na aba Terreno, teste outra {seed} até gostar do pico. Esta é a 33." }, (t) => t.terrain({ seed: 33 })],
    [{ en: "Press Tab over the graph and type “{erodeYL} 72”. Its kind, “{pick_valleys}”, cuts the slopes like real rivers.", pt: "Aperte Tab sobre o grafo e digite “{erodeYL} 72”. O tipo “{pick_valleys}” corta as encostas como rios de verdade." }, (t) => t.add("erodeYL", { amount: 72, a: 0, set: { style: "valleys" } })],
    [{ en: "{set_fill} at 30 gives the valleys a calm, flat floor.", pt: "{set_fill} em 30 dá aos vales um fundo plano e calmo." }, async (t) => { await t.settings({ fill: 30 }); await t.ready(); }],
    [{ en: "Add {iceCutYL}: old glaciers round the valleys and soften the folds.", pt: "Adicione {iceCutYL}: geleiras antigas arredondam os vales e suavizam as dobras." }, (t) => t.add("iceCutYL", { amount: 30, a: 1, set: { style: "trough" } })],
    [{ en: "Now the colour. Add {rampYL} with a dry green palette and darken it.", pt: "Agora a cor. Adicione {rampYL} com uma paleta verde seca e escureça." }, (t) => t.add("rampYL", { amount: 45, a: 2, set: { ramp: "cerrado", light: -22 } })],
    [{ en: "A second {rampYL}, for the rock. Lower {set_saturation} to turn it grey.", pt: "Outra {rampYL}, para a rocha. Baixe a {set_saturation} para ela ficar cinza." }, (t) => t.add("rampYL", { amount: 45, a: 2, set: { ramp: "granite", saturation: -65 } })],
    [{ en: "{layerYL} puts the rock over the green. {set_slopeLow} at 38 keeps it on steep ground only.", pt: "A {layerYL} põe a rocha sobre o verde. Com {set_slopeLow} em 38, ela fica só no terreno íngreme." }, (t) => t.add("layerYL", { amount: 100, a: 3, b: 4, c: 2, set: { slopeLow: 38, soft: 24 } })],
    [{ en: "Add {snowfieldYL} on the carved terrain and set the {set_line}.", pt: "Adicione {snowfieldYL} sobre o terreno esculpido e ajuste a {set_line}." }, (t) => t.add("snowfieldYL", { amount: 45, a: 2, set: { line: 58, melt: 50 } })],
    [{ en: "Click “{pick_snow}” under {tapsTitle}: this mask says where the snow lies.", pt: "Clique em “{pick_snow}” em {tapsTitle}: essa máscara diz onde há neve." }, (t) => t.tap(6, "snow")],
    [{ en: "Give the snow its colour and lay it on top through the mask.", pt: "Dê cor à neve e ponha essa camada por cima usando a máscara." }, async (t) => { await t.add("rampYL", { amount: 15, a: 6, set: { ramp: "ice-cap" } }); await t.add("layerYL", { amount: 100, a: 5, b: 8, mask: 7 }); }],
    [{ en: "{surfaceYL} joins height and colour. This is the node you export.", pt: "A {surfaceYL} junta altura e cor. É esse node que você exporta." }, (t) => t.add("surfaceYL", { amount: 100, a: 6, b: 9 })],
    [{ en: "Raise the detail of the view and look around.", pt: "Aumente o detalhe da vista e olhe em volta." }, async (t) => { await t.quality(1025); await t.show(); }],
  ],
};

export const river = {
  view: DAY,
  title: { en: "A river across a valley", pt: "Um rio cortando um vale" },
  sub: { en: "A wide valley, a winding river and its water painted by a mask", pt: "Um vale largo, um rio sinuoso e a água pintada por uma máscara" },
  steps: [
    [{ en: "Start with {ridges} alone and delete {thermal}.", pt: "Comece só com {ridges} e apague {thermal}." }, clean],
    [{ en: "Change {set_style} to “{pick_natural}” and lower {heightScale} to 180 m: a river needs gentle ground.", pt: "Troque {set_style} para “{pick_natural}” e baixe {heightScale} para 180 m: um rio pede terreno suave." }, async (t) => { await t.select(0); await t.tab("node"); await t.settings(NATURAL); await t.terrain({ relief: 180 }); }],
    [{ en: "Add {erodeYL}. Raise {set_fill} and {set_deposit} for a flat valley floor.", pt: "Adicione {erodeYL}. Suba {set_fill} e {set_deposit} para ter um fundo de vale plano." }, (t) => t.add("erodeYL", { amount: 60, a: 0, set: { style: "valleys", deposit: 70, fill: 80 } })],
    [{ en: "Add {meanderYL}. It finds the low ground and carves its curves.", pt: "Adicione {meanderYL}. Ele acha a parte baixa e escava as curvas." }, (t) => t.add("meanderYL", { amount: 70, a: 1 })],
    [{ en: "Make it wider with {set_river}.", pt: "Deixe o rio mais largo em {set_river}." }, async (t) => { await t.settings({ river: 60 }); await t.ready(); }],
    [{ en: "Click “{pick_water}” under {tapsTitle}: you get a mask of the river.", pt: "Clique em “{pick_water}” em {tapsTitle}: você ganha uma máscara do rio." }, (t) => t.tap(2, "water")],
    [{ en: "Add {rampYL} with a meadow palette for the land.", pt: "Adicione {rampYL} com uma paleta de prado para o solo." }, (t) => t.add("rampYL", { amount: 50, a: 2, set: { ramp: "meadow" } })],
    [{ en: "Add {swatchYL} with two blues for the water.", pt: "Adicione {swatchYL} com dois azuis para a água." }, (t) => t.add("swatchYL", { amount: 50, a: 2, colors: ["#134a63", "#23718c"] })],
    [{ en: "{layerYL}: land on A, water on B and the river on {maskYL}.", pt: "{layerYL}: solo em A, água em B e o rio em {maskYL}." }, (t) => t.add("layerYL", { amount: 100, a: 4, b: 5, mask: 3 })],
    [{ en: "Finish with {surfaceYL} and look at the river from above.", pt: "Termine com {surfaceYL} e veja o rio do alto." }, async (t) => { await t.add("surfaceYL", { amount: 100, a: 2, b: 6 }); await t.quality(1025); await t.show(); }],
  ],
};

export const forest = {
  view: DAY,
  title: { en: "Forest, cliffs and waterfalls", pt: "Floresta, paredões e quedas d'água" },
  sub: { en: "Rock steps turn a river into waterfalls; plants fill the rest", pt: "Degraus de rocha criam quedas no rio; as plantas ocupam o resto" },
  steps: [
    [{ en: "Start with natural {ridges}, 420 m high.", pt: "Comece com {ridges} no tipo natural, com 420 m de altura." }, async (t) => { await clean(t); await t.settings(NATURAL); await t.terrain({ relief: 420 }); }],
    [{ en: "Add {erodeYL} and raise {set_fill}: water needs flat ground too.", pt: "Adicione {erodeYL} e suba {set_fill}: a água também precisa de chão plano." }, (t) => t.add("erodeYL", { amount: 45, a: 0, set: { style: "valleys", fill: 60 } })],
    [{ en: "Add {meanderYL} before the rock: it decides where the water runs.", pt: "Adicione {meanderYL} antes da rocha: ele decide por onde a água passa." }, (t) => t.add("meanderYL", { amount: 60, a: 1, set: { river: 70, bed: 60 } })],
    [{ en: "Now {bedsYL}: hard beds become steps. Where the river crosses a step, there is a waterfall.", pt: "Agora {bedsYL}: as camadas duras viram degraus. Onde o rio cruza um degrau, nasce uma queda d'água." }, (t) => t.add("bedsYL", { amount: 85, a: 2, set: { style: "steps", spacing: 70, hard: 70, tilt: 4, warp: 45 } })],
    [{ en: "Add {plantsYL}. Trees grow where there is soil and moisture, not on the cliffs.", pt: "Adicione {plantsYL}. As árvores crescem onde há solo e umidade, não nos paredões." }, (t) => t.add("plantsYL", { amount: 75, a: 3, set: { treeLine: 100, moisture: 85, deadZones: 0, canopy: 60 } })],
    [{ en: "Click “{pick_forest}” to get the mask of the forest.", pt: "Clique em “{pick_forest}” para ganhar a máscara da floresta." }, (t) => t.tap(4, "forest")],
    [{ en: "Two palettes: meadow for the open ground, rainforest green for the trees, joined by the mask.", pt: "Duas paletas: prado para o campo aberto e verde de mata para as árvores, unidas pela máscara." }, async (t) => { await t.add("rampYL", { amount: 50, a: 4, set: { ramp: "meadow" } }); await t.add("rampYL", { amount: 40, a: 4, set: { ramp: "tropical" } }); await t.add("layerYL", { amount: 100, a: 6, b: 7, mask: 5 }); }],
    [{ en: "Granite on the steep walls, with another {layerYL}.", pt: "Granito nas paredes íngremes, com outra {layerYL}." }, async (t) => { await t.add("rampYL", { amount: 60, a: 4, set: { ramp: "granite" } }); await t.add("layerYL", { amount: 100, a: 8, b: 9, c: 4, set: { slopeLow: 62, breakup: 20 } }); }],
    [{ en: "Back to {meanderYL}: click “{pick_water}” and paint the river blue.", pt: "Volte ao {meanderYL}: clique em “{pick_water}” e pinte o rio de azul." }, async (t) => { await t.tap(2, "water"); await t.add("swatchYL", { amount: 50, a: 4, colors: ["#2f7f95", "#2f7f95"] }); await t.add("layerYL", { amount: 100, a: 10, b: 12, mask: 11 }); }],
    [{ en: "The foam: white, same river mask, only where it is steep. Those are the waterfalls.", pt: "A espuma: branco, a mesma máscara do rio, só onde é íngreme. São as quedas d'água." }, async (t) => { await t.add("swatchYL", { amount: 50, a: 4, colors: ["#f4f9fb", "#ffffff"] }); await t.add("layerYL", { amount: 100, a: 13, b: 14, c: 4, mask: 11, set: { slopeLow: 62, soft: 10, breakup: 0 } }); }],
    [{ en: "Join everything in {surfaceYL} and look around.", pt: "Junte tudo na {surfaceYL} e olhe em volta." }, async (t) => { await t.add("surfaceYL", { amount: 100, a: 4, b: 15 }); await t.quality(1025); await t.show(); }],
  ],
};

export const canyon = {
  view: DAY,
  title: { en: "Canyons and gorges", pt: "Cânions e desfiladeiros" },
  sub: { en: "Rock layers, side gorges and a river at the bottom", pt: "Camadas de rocha, desfiladeiros laterais e um rio no fundo" },
  steps: [
    [{ en: "Add {canyon} at 30 and delete the starter nodes.", pt: "Adicione {canyon} em 30 e apague os nodes iniciais." }, (t) => base(t, "canyon", { amount: 30 })],
    [{ en: "In the Terrain tab, set {heightScale} to 480 m.", pt: "Na aba Terreno, ponha {heightScale} em 480 m." }, (t) => t.terrain({ relief: 480 })],
    [{ en: "A plateau is never flat: {mix} the canyon with a little {noise}.", pt: "Um platô nunca é plano: use {mix} para juntar o cânion com um pouco de {noise}." }, async (t) => { await t.add("noise", { amount: 30 }); await t.add("mix", { amount: 25, a: 0, b: 1 }); }],
    [{ en: "Add {bedsYL} and choose “{pick_steps}”: hard and soft beds cut the walls.", pt: "Adicione {bedsYL} e escolha “{pick_steps}”: camadas duras e moles recortam as paredes." }, (t) => t.add("bedsYL", { amount: 100, a: 2, set: { style: "steps", spacing: 60, hard: 95 } })],
    [{ en: "{erodeYL} at 60 opens the side gorges. A high {set_angle} keeps the walls steep.", pt: "{erodeYL} em 60 abre os desfiladeiros laterais. {set_angle} alto mantém as paredes íngremes." }, (t) => t.add("erodeYL", { amount: 60, a: 3, set: { style: "valleys", softness: 10, angle: 100 } })],
    [{ en: "Add {waterYL} at 14: the river fills the bottom of the canyon.", pt: "Adicione {waterYL} em 14: o rio ocupa o fundo do cânion." }, (t) => t.add("waterYL", { amount: 14, a: 4 })],
    [{ en: "Colour the eroded rock with {rampYL}: pale desert for the plateau.", pt: "Dê cor à rocha com {rampYL}: deserto claro para o platô." }, (t) => t.add("rampYL", { amount: 45, a: 4, set: { ramp: "stone-desert", saturation: -30 } })],
    [{ en: "Another palette, redder, goes only on the steep walls.", pt: "Outra paleta, mais vermelha, vai só nas paredes íngremes." }, async (t) => { await t.add("rampYL", { amount: 45, a: 4, set: { ramp: "atlas" } }); await t.add("layerYL", { amount: 100, a: 6, b: 7, c: 4, set: { slopeLow: 20, soft: 18 } }); }],
    [{ en: "{weatherYL} lightens worn edges and darkens the cracks.", pt: "O {weatherYL} clareia as bordas gastas e escurece as fendas." }, (t) => t.add("weatherYL", { amount: 60, a: 8, b: 4 })],
    [{ en: "The water: a dark blue-green {rampYL} below, the rock above {set_altLow} 14.", pt: "A água: uma {rampYL} verde-azulada escura embaixo e a rocha acima de {set_altLow} 14." }, async (t) => { await t.add("rampYL", { amount: 45, a: 4, set: { ramp: "boreal", light: -25 } }); await t.add("layerYL", { amount: 100, a: 10, b: 9, c: 4, set: { altLow: 14, soft: 1, breakup: 0 } }); }],
    [{ en: "{surfaceYL}: the height with water on A, the colour on B. Look around.", pt: "{surfaceYL}: a altura com água em A e a cor em B. Olhe em volta." }, async (t) => { await t.add("surfaceYL", { amount: 100, a: 5, b: 11 }); await t.quality(1025); await t.show(); }],
  ],
};
