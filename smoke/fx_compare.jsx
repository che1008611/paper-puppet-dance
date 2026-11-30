/* fx_compare.jsx - step 3 of the smoke test: put the four distort candidates on
   the same still, at a strong setting, in one comp so a single rendered frame
   shows which one can produce a "body twisting left/right" deformation.
   run:  effectcraft-cli.exe --empty --save-as out/fx.ecproj script fx_compare.jsx
         effectcraft-cli.exe --project out/fx.ecproj render-frame \
              --comp FX_Compare --time 0 --out out/fx_compare.png
*/
var S = "D:/<projects>/projects/puppet-dance/smoke/";
var comp = app.project.items.addComp("FX_Compare", 1600, 600, 1.0, 2.0, 30);
comp.bgColor = [0.10, 0.11, 0.14];
var item = app.project.importFile(new ImportOptions(new File(S + "assets/square.png")));

function panel(name, x, effectId, setup) {
    var L = comp.layers.add(item);
    L.name = name;
    L.property("Transform").property("Position").setValue([x, 300]);
    L.property("Transform").property("Scale").setValue([100, 100]);
    var e = L.effects.addProperty(effectId);
    try { setup(e); } catch (err) { writeLn("  [FAIL] " + name + ": " + err); }
    writeLn("  " + name + " <- " + effectId + " (" + e.name + ")");
    return e;
}

writeLn("panels: 1=Twirl 2=Twist Wipe 3=Flexible Bend 4=Warp/Twist");

// 1) Twirl: rotation that falls off from a centre point (a swirl, not a shear)
panel("1_Twirl", 200, "ec.distort.twirl", function (e) {
    e.property("Angle").setValue(60);
    e.property("Twirl Radius").setValue(80);
    e.property("Twirl Center").setValue([0.5, 0.5]);
});
// 2) Twist Wipe: a page-turn style wipe - needs a "Backside" layer to be useful
panel("2_TwistWipe", 600, "ec.transition.cctwister", function (e) {
    e.property("Completion").setValue(45);
    e.property("Axis").setValue(0);
    e.property("Shading").setValue(false);
});
// 3) Flexible Bend: bends the layer around a top/base axis pair
panel("3_FlexBend", 1000, "ec.distort.ccbender", function (e) {
    e.property("Amount").setValue(70);
    e.property("Style").setValue(0);              // 0 Bend, 1 Marilyn, 2 Sharp, 3 Boxer
    e.property("Top").setValue([0.5, 0.0]);
    e.property("Base").setValue([0.5, 1.0]);
});
// 4) Warp with warpStyle 14 = Twist, axis 1 = Vertical
panel("4_WarpTwist", 1400, "ec.distort.warp", function (e) {
    e.property("Warp Style").setValue(14);        // 14 = Twist
    e.property("Warp Axis").setValue(1);          // 1 = Vertical
    e.property("Bend").setValue(60);
});
"fx compare ok";
