/* Paper-puppet walk cycle, EffectCraft 0.23.1 headless.
   Run: effectcraft-cli.exe --empty --save-as out/puppet.ecproj script build.jsx   */

var S = "D:/<projects>/projects/puppet-dance/assets/";
var OUT = "D:/<projects>/projects/puppet-dance/out/";
var FPS = 30, CYCLE = 24, DUR = 6.4, S_ = 0.65;

var comp = app.project.items.addComp("PuppetWalk", 1080, 1920, 1.0, DUR, FPS);
comp.bgColor = [0.93, 0.96, 0.99];

function place(name, file, anchor, pos, parent) {
    var item = app.project.importFile(new ImportOptions(new File(S + file)));
    var L = comp.layers.add(item);
    L.name = name;
    var T = L.property("Transform");
    T.property("Anchor Point").setValue(anchor);
    T.property("Scale").setValue([S_ * 100, S_ * 100]);
    T.property("Position").setValue(pos);
    if (parent) L.parent = parent;
    return L;
}

/* ---- layers (bottom to top) ---- */
var item = app.project.importFile(new ImportOptions(new File(S + "bg.png")));
var bg = comp.layers.add(item); bg.name = "BG";

var hip = comp.layers.addNull(); hip.name = "Rig_Hip";
hip.property("Transform").property("Position").setValue([540, 671]);

var body = place("Body", "body.png", [768, 900], [540, 671], hip);
var armL = place("ArmL", "armL.png", [560, 585], [404.8, 465.9], body);
var armR = place("ArmR", "armR.png", [985, 505], [681.1, 413.9], body);
var head = place("Head", "head.png", [800, 340], [560.8, 306.6], body);

/* layers.add puts each new layer on top: final stack is Head, ArmR, ArmL, Body, Hip, BG */

/* ---- body twist (Warp, style 14 = Twist on the vertical axis) ---- */
var warp = body.effects.addProperty("ec.distort.warp");
warp.property("Warp Style").setValue(14);
warp.property("Warp Axis").setValue(1);
var bend = warp.property("Bend");
bend.setValue(0);

/* ---- helpers ---- */
function key(prop, frames, values) {
    for (var i = 0; i < frames.length; i++) prop.setValueAtTime(frames[i] / FPS, values[i]);
    prop.expression = 'loopOut("cycle")';
}
var F = [0, 6, 12, 18, 24];

key(bend, F, [10, 0, -10, 0, 10]);

var hipT = hip.property("Transform");
key(hipT.property("Rotation"), F, [2.2, 0, -2.2, 0, 2.2]);
key(hipT.property("Position"), F, [[534, 671], [540, 676], [546, 671], [540, 676], [534, 671]]);

key(head.property("Transform").property("Rotation"), F, [-2.5, 0, 2.5, 0, -2.5]);
key(armL.property("Transform").property("Rotation"), F, [-7, 0, 7, 0, -7]);
key(armR.property("Transform").property("Rotation"), F, [7, 0, -7, 0, 7]);

/* subtle breathing squash on the whole rig */
key(hip.property("Transform").property("Scale"), F, [[100, 99.4], [100, 100.6], [100, 99.4], [100, 100.6], [100, 99.4]]);

app.project.save(new File(OUT + "puppet.ecproj"));
writeLn("saved " + app.project.file.fsName + "  layers=" + comp.numLayers);
"build ok";
