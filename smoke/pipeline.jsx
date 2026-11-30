/* ============================================================================
   pipeline.jsx - EffectCraft headless smoke test: paper-puppet walk cycle
   ----------------------------------------------------------------------------
   Verified against: effectcraft-cli.exe 0.23.1 (AE 26 compatible scripting)
   Run from D:/<projects>/projects/puppet-dance/smoke
   (global options --empty/--project/--save-as come BEFORE the subcommand):
     E="D:/软件66/EffectCraft/effectcraft-cli.exe"
     "$E" --empty --save-as out/puppet.ecproj script pipeline.jsx
     "$E" --project out/puppet.ecproj render-frame \
          --comp Puppet_Dance --time 0.2 --out out/frame_0.2.png --transparent
     "$E" --project out/puppet.ecproj render-frame \
          --comp Puppet_Dance --time 1.2 --out out/frame_1.2.png --transparent
     "$E" --project out/puppet.ecproj render --comp Puppet_Dance \
          --out out/puppet_walk.mp4 --format h264 --fps 30 --start 0 --end 1
     ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames \
          -show_entries format=duration out/puppet_walk.mp4
   (`--frame N` is 0-based: frame 6 == 0.200 s at 30 fps)

   Conventions confirmed by testing:
     * time / duration / frameRate  -> seconds, 30 fps means frameDuration 1/30
     * position / anchorPoint       -> LAYER pixels (400x400 still => anchor
                                       default [200,200]; [200,400] = bottom edge)
     * after layer.parent = X the Position value is stored in PARENT space,
       but the on-screen position is preserved (AE behaviour)
     * writeLn(str) prints to stdout; a thrown error exits 1 and prints
       `file:line:col: ErrorType: message`
   ============================================================================ */

var S = "D:/<projects>/projects/puppet-dance/smoke/";   // forward slashes only

function tryIt(label, fn) {
    try { var r = fn(); writeLn("  [OK]   " + label + (r === undefined ? "" : "  -> " + r)); return r; }
    catch (e) { writeLn("  [FAIL] " + label + "  -> " + e.toString()); return null; }
}
function v(p) { try { return String(p.value); } catch (e) { return "?"; } }

/* --- 1. composition ------------------------------------------------------ */
writeLn("== 1. composition ==");
var comp = app.project.items.addComp("Puppet_Dance", 1080, 1920, 1.0, 3.0, 30);
comp.bgColor = [0.09, 0.10, 0.14];
writeLn("  comp id=" + comp.id + " " + comp.width + "x" + comp.height +
        " fps=" + comp.frameRate + " dur=" + comp.duration +
        " frameDuration=" + comp.frameDuration);

/* --- 2. footage, layers, parenting -------------------------------------- */
writeLn("== 2. footage + layers + parenting ==");
// NOTE: File.exists is not implemented (always false) - importFile works anyway.
var item = app.project.importFile(new ImportOptions(new File(S + "assets/square.png")));
writeLn("  imported item id=" + item.id + " name=" + item.name +
        " " + item.width + "x" + item.height);

// 2a. hip null - the pivot of the whole puppet
var hip = comp.layers.addNull();
hip.name = "Rig_Hip";
var hipPos = hip.property("Transform").property("Position");
hipPos.setValue([540, 1480]);
writeLn("  null Rig_Hip pos=" + v(hipPos) + " nullLayer=" + hip.nullLayer);

// 2b. torso: the still, scaled down, anchored at its BOTTOM edge (layer px)
var torso = comp.layers.add(item);
torso.name = "Torso";
var T = torso.property("Transform");
T.property("Anchor Point").setValue([200, 400]);  // bottom-centre of the 400x400 png
T.property("Scale").setValue([55, 70]);
T.property("Position").setValue([540, 1100]);     // comp space, before parenting
T.property("Rotation").setValue(0);
writeLn("  torso anchor=" + v(T.property("Anchor Point")) +
        " scale=" + v(T.property("Scale")) +
        " pos(before parent)=" + v(T.property("Position")));

// 2c. parent -> Position is re-expressed in parent space, picture must not move
var before = v(T.property("Position"));
torso.parent = hip;
writeLn("  torso.parent=" + (torso.parent ? torso.parent.name : "null") +
        " pos(before)=" + before + " pos(after)=" + v(T.property("Position")));

// 2d. a probe layer that carries the other three distort effects (video off)
var probe = comp.layers.add(item);
probe.name = "FX_Probe";
probe.property("Transform").property("Position").setValue([900, 1700]);
probe.property("Transform").property("Scale").setValue([20, 20]);
tryIt("probe.enabled=false (Video switch)", function () { probe.enabled = false; return "enabled=" + probe.enabled; });

/* --- 3. distort effects -------------------------------------------------- */
writeLn("== 3. effects: which one can twist the body ==");
// Twirl: polar rotation about a point - the real "body twist"
var twirl = torso.effects.addProperty("ec.distort.twirl");
writeLn("  Twirl idx=" + twirl.propertyIndex + " name=" + twirl.name +
        " matchName=" + twirl.matchName);
var angle = twirl.property("Angle");        // scalar, degrees
var radius = twirl.property("Twirl Radius");// 0..100 scalar (default 30)
var center = twirl.property("Twirl Center");// vec2, normalised 0..1
radius.setValue(55);
center.setValue([0.5, 0.25]);               // pivot high on the torso
writeLn("  Twirl params: angle=" + v(angle) + " radius=" + v(radius) +
        " center=" + v(center));

// the other three, applied to the probe layer only (to record id/param names)
tryIt("Twist Wipe (ec.transition.cctwister) params Completion/Axis/Center",
    function () { var e = probe.effects.addProperty("ec.transition.cctwister");
                   return e.property("Completion").name + "," + e.property("Axis").name + "," + e.property("Center").name; });
tryIt("Flexible Bend (ec.distort.ccbender) params amount/style/top/base",
    function () { var e = probe.effects.addProperty("ec.distort.ccbender"); return e.property(1).name; });
tryIt("Warp (ec.distort.warp) warpStyle=14 is Twist",
    function () { var e = probe.effects.addProperty("ec.distort.warp"); e.property("Warp Style").setValue(14); e.property("Bend").setValue(35); return "style=" + e.property("Warp Style").value + " bend=" + e.property("Bend").value; });

/* MEASURED VERDICT (see FINDINGS.md):
   - ec.distort.warp   warpStyle 14 = Twist + warpAxis 1 = Vertical  -> clean body twist
   - ec.distort.twirl  swirl about a point                           -> torso wobble (used below)
   - ec.transition.cctwister  is a page-turn transition, needs a Backside layer
   - ec.distort.ccbender (Flexible Bend) writes its params but changes NO pixel
   To use Warp/Twist on the torso instead of Twirl, replace the Twirl block with:
     var warp = torso.effects.addProperty("ec.distort.warp");
     warp.property("Warp Style").setValue(14);   // 14 = Twist  (-100..100 on Bend)
     warp.property("Warp Axis").setValue(1);     // 1 = Vertical
     warp.property("Bend").setValue(60);
     warp.property("Bend").setValueAtTime(0, 0);
     warp.property("Bend").setValueAtTime(1, 60);   // key times are COMP seconds
*/

/* --- 4. keyframes + expression ------------------------------------------ */
writeLn("== 4. keyframes + loopOut expression ==");
// 3 keys 1 s apart: with a 0.5 s cycle the frames at 0.2 s and 1.2 s would land
// on the same phase and look identical, which hides sign errors.
angle.setValueAtTime(0.0, 0);
angle.setValueAtTime(1.0, 25);
angle.setValueAtTime(2.0, -25);
writeLn("  angle numKeys=" + angle.numKeys +
        " keys=" + angle.keyTime(1) + ":" + angle.keyValue(1) + " " +
                    angle.keyTime(2) + ":" + angle.keyValue(2) + " " +
                    angle.keyTime(3) + ":" + angle.keyValue(3) +
        " isTimeVarying=" + angle.isTimeVarying);
tryIt("key interpolation type of key 2", function () { return angle.keyInInterpolationType(2); });
angle.expression = 'loopOut("cycle")';
writeLn("  expression written, read back = " + angle.expression +
        "  enabled=" + angle.expressionEnabled);
writeLn("  evaluated: t=0.2 -> " + angle.valueAtTime(0.2) +
        " | t=1.2 -> " + angle.valueAtTime(1.2) +
        " | t=3.2 -> " + angle.valueAtTime(3.2));

// hip sway so the walk cycle is visible even without the deform
tryIt("hip rotation keys + loopOut", function () {
    var r = hip.property("Transform").property("Rotation");
    r.setValueAtTime(0.0, 0); r.setValueAtTime(0.75, 5);
    r.setValueAtTime(1.5, 0); r.setValueAtTime(2.25, -5);
    r.expression = 'loopOut("cycle")';
    return "keys=" + r.numKeys + " expr=" + r.expression;
});

/* --- 5. sanity report ---------------------------------------------------- */
writeLn("== 5. summary ==");
writeLn("  comp layers=" + comp.numLayers + " items=" + app.project.numItems);
for (var i = 1; i <= comp.numLayers; i++) {
    var L = comp.layer(i);
    writeLn("  #" + i + " " + L.name + " parent=" + (L.parent ? L.parent.name : "-") +
            " pos=" + v(L.property("Transform").property("Position")) +
            " enabled=" + L.enabled);
}
app.project.save(new File(S + "out/puppet.ecproj"));
writeLn("project saved by script: " + app.project.file.fsName);
"pipeline ok";
