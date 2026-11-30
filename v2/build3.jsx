/* Paper-puppet sway loop v3 — parts assembled from parts_v2, baked to 1080x1920.
   Run: effectcraft-cli.exe --empty --save-as out/puppet3.ecproj script v2/build3.jsx */

var S = "D:/<projects>/projects/puppet-dance/v2/comp/";
var BG = "D:/<projects>/projects/puppet-dance/v2/bg3.png";
var OUT = "D:/<projects>/projects/puppet-dance/out/";
var FPS = 30, DUR = 4.0;

var comp = app.project.items.addComp("PuppetSway", 1080, 1920, 1.0, DUR, FPS);

var item = app.project.importFile(new ImportOptions(new File(BG)));
var bg = comp.layers.add(item); bg.name = "BG";

function place(name, file, joint) {
    var it = app.project.importFile(new ImportOptions(new File(S + file)));
    var L = comp.layers.add(it);
    L.name = name;
    var T = L.property("Transform");
    T.property("Anchor Point").setValue(joint);
    T.property("Position").setValue(joint);
    return L;
}

function pivot(name, joint) {
    var N = comp.layers.addNull();
    N.name = name;
    var T = N.property("Transform");
    T.property("Anchor Point").setValue(joint);
    T.property("Position").setValue(joint);
    return N;
}

var ROOT = [540, 1885];
var TORSO = [552.95, 533.07];
var LSH = [489, 634];
var RSH = [642, 611];
var FH = [559.8, 97.4];
var BH = [552.95, 172.76];
var EYE_L = [504.59, 361.13];
var EYE_R = [601.31, 361.13];

var root = pivot("Rig_Root", ROOT);

/* stacking order = add order, bottom -> top */
var back_hair = place("BackHair", "back_hair.png", BH);
var dress     = place("Dress", "dress.png", ROOT);
var face      = place("Face", "face.png", TORSO);
var brow_l    = place("BrowL", "brow_left.png", TORSO);
var brow_r    = place("BrowR", "brow_right.png", TORSO);
var eye_l     = place("EyeL", "eye_left.png", EYE_L);
var eye_r     = place("EyeR", "eye_right.png", EYE_R);
var nose      = place("Nose", "nose.png", TORSO);
var mouth     = place("Mouth", "mouth.png", TORSO);
var front_hair = place("FrontHair", "front_hair.png", FH);
var sleeve_l  = place("SleeveL", "sleeve_left.png", LSH);
var hand_book = place("HandBook", "hand_book.png", RSH);

var torso = pivot("Rig_Torso", TORSO);
var fh = pivot("Rig_FrontHair", FH);
var bh = pivot("Rig_BackHair", BH);
var lsh = pivot("Rig_ShoulderL", LSH);
var rsh = pivot("Rig_ShoulderR", RSH);

dress.parent = root;
torso.parent = root;
lsh.parent = root;
rsh.parent = root;

face.parent = torso;
brow_l.parent = torso;
brow_r.parent = torso;
eye_l.parent = torso;
eye_r.parent = torso;
nose.parent = torso;
mouth.parent = torso;
fh.parent = torso;
front_hair.parent = fh;
bh.parent = torso;
back_hair.parent = bh;
sleeve_l.parent = lsh;
hand_book.parent = rsh;

function key(prop, frames, values) {
    for (var i = 0; i < frames.length; i++) prop.setValueAtTime(frames[i] / FPS, values[i]);
    prop.expression = 'loopOut("cycle")';
}

var F = [0, 15, 30, 45, 60, 75, 90, 105, 120];
function rot(L) { return L.property("Transform").property("Rotation"); }
function pos(L) { return L.property("Transform").property("Position"); }

key(rot(root), F, [0, 1.0, 0, -1.0, 0, 1.0, 0, -1.0, 0]);
var rp = pos(root), rv = rp.value.slice(0, 2);
key(rp, F, [[rv[0], rv[1]], [rv[0], rv[1] + 3], [rv[0], rv[1]], [rv[0], rv[1] + 3],
            [rv[0], rv[1]], [rv[0], rv[1] + 3], [rv[0], rv[1]], [rv[0], rv[1] + 3], [rv[0], rv[1]]]);

key(rot(dress), F, [0, -0.5, 0, 0.5, 0, -0.5, 0, 0.5, 0]);
key(rot(torso), F, [0, 1.6, 0, -1.6, 0, 1.6, 0, -1.6, 0]);
var tp = pos(torso), tv = tp.value.slice(0, 2);
key(tp, F, [[tv[0], tv[1]], [tv[0] + 2, tv[1]], [tv[0], tv[1]], [tv[0] - 2, tv[1]],
            [tv[0], tv[1]], [tv[0] + 2, tv[1]], [tv[0], tv[1]], [tv[0] - 2, tv[1]], [tv[0], tv[1]]]);
key(rot(fh), F, [0, 1.2, 0, -1.2, 0, 1.2, 0, -1.2, 0]);
key(rot(bh), F, [0, 3.0, 0, -3.0, 0, 3.0, 0, -3.0, 0]);
key(rot(lsh), F, [0, 4.0, 0, -4.0, 0, 4.0, 0, -4.0, 0]);
key(rot(rsh), F, [0, -2.2, 0, 2.2, 0, -2.2, 0, 2.2, 0]);

var BF = [0, 84, 86, 89, 120];
key(eye_l.property("Transform").property("Scale"), BF,
    [[100, 100], [100, 100], [100, 6], [100, 100], [100, 100]]);
key(eye_r.property("Transform").property("Scale"), BF,
    [[100, 100], [100, 100], [100, 6], [100, 100], [100, 100]]);

app.project.save(new File(OUT + "puppet3.ecproj"));
writeLn("saved " + app.project.file.fsName + " layers=" + comp.numLayers);
"build ok";
