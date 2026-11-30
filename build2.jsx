/* Paper-puppet walk cycle v2 — 9 free parts from the layer pack (assets5/).
   Run: effectcraft-cli.exe --empty --save-as out/puppet2.ecproj script build2.jsx */

var S = "D:/<projects>/projects/puppet-dance/assets5/";
var OUT = "D:/<projects>/projects/puppet-dance/out/";
var FPS = 30, DUR = 6.4, S_ = 0.65, OFFX = 41, OFFY = 65.5;

var comp = app.project.items.addComp("PuppetWalk", 1080, 1920, 1.0, DUR, FPS);
comp.bgColor = [0.93, 0.96, 0.99];

function P(a) { return [a[0] * S_ + OFFX, a[1] * S_ + OFFY]; }

function place(name, file, anchor) {
    var item = app.project.importFile(new ImportOptions(new File(S + file)));
    var L = comp.layers.add(item);
    L.name = name;
    var T = L.property("Transform");
    T.property("Anchor Point").setValue(anchor);
    T.property("Scale").setValue([S_ * 100, S_ * 100]);
    T.property("Position").setValue(P(anchor));
    return L;
}

/* ---- background ---- */
var item = app.project.importFile(new ImportOptions(new File("D:/<projects>/projects/puppet-dance/assets/bg.png")));
var bg = comp.layers.add(item); bg.name = "BG";

/* ---- root ---- */
var hip = comp.layers.addNull(); hip.name = "Rig_Hip";
hip.property("Transform").property("Position").setValue(P([768, 1150]));

/* ---- parts, bottom -> top (add order = stacking order) ---- */
var back_hair = place("BackHair", "back_hair.png", [768, 320]);
var bootL     = place("BootL",    "bootL.png",     [682, 2390]);
var bootR     = place("BootR",    "bootR.png",     [900, 2390]);
var skirt     = place("Skirt",    "skirt.png",     [768, 1150]);
var armL      = place("ArmL",     "armL.png",      [465, 940]);
var armR      = place("ArmR",     "armR.png",      [1087, 940]);
var torso     = place("Torso",    "torso.png",     [768, 1150]);
var face      = place("Face",     "face.png",      [768, 470]);
var side_hair = place("SideHair", "side_hair.png", [768, 400]);
var bangs     = place("Bangs",    "bangs.png",     [768, 200]);

/* ---- hierarchy (assign after placement: EffectCraft keeps the world transform) ---- */
torso.parent = hip;
skirt.parent = hip;
bootL.parent = hip;
bootR.parent = hip;
armL.parent = torso;
armR.parent = torso;
face.parent = torso;
side_hair.parent = torso;
bangs.parent = torso;
back_hair.parent = torso;

/* ---- keys ---- */
function key(prop, frames, values) {
    for (var i = 0; i < frames.length; i++) prop.setValueAtTime(frames[i] / FPS, values[i]);
    prop.expression = 'loopOut("cycle")';
}
var F = [0, 6, 12, 18, 24];
var base = P([768, 1150]);

key(hip.property("Transform").property("Rotation"), F, [2.6, 0, -2.6, 0, 2.6]);
key(hip.property("Transform").property("Position"), F,
    [[base[0], base[1] + 9], [base[0], base[1]], [base[0], base[1] + 9], [base[0], base[1]], [base[0], base[1] + 9]]);

key(face.property("Transform").property("Rotation"), F, [-2.8, 0, 2.8, 0, -2.8]);
key(bangs.property("Transform").property("Rotation"), F, [-1.6, 0, 1.6, 0, -1.6]);
key(side_hair.property("Transform").property("Rotation"), F, [-3.5, 0, 3.5, 0, -3.5]);
key(back_hair.property("Transform").property("Rotation"), F, [-2.0, 0, 2.0, 0, -2.0]);
key(skirt.property("Transform").property("Rotation"), F, [-1.4, 0, 1.4, 0, -1.4]);

key(armL.property("Transform").property("Rotation"), F, [-12, 0, 12, 0, -12]);
key(armR.property("Transform").property("Rotation"), F, [12, 0, -12, 0, 12]);

var bLp = bootL.property("Transform").property("Position");
var bRp = bootR.property("Transform").property("Position");
var vL = bLp.value.slice(0, 2), vR = bRp.value.slice(0, 2);
key(bootL.property("Transform").property("Rotation"), F, [16, 0, -16, 0, 16]);
key(bootR.property("Transform").property("Rotation"), F, [-16, 0, 16, 0, -16]);
key(bLp, F, [[vL[0], vL[1]], [vL[0], vL[1]], [vL[0], vL[1]], [vL[0], vL[1] - 6], [vL[0], vL[1]]]);
key(bRp, F, [[vR[0], vR[1]], [vR[0], vR[1] - 6], [vR[0], vR[1]], [vR[0], vR[1]], [vR[0], vR[1]]]);

app.project.save(new File(OUT + "puppet2.ecproj"));
writeLn("saved " + app.project.file.fsName + "  layers=" + comp.numLayers);
"build ok";
