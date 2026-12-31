# Launcher Design Report (P#1 ground station, for drone P#2)

Author: Claude Sonnet 5.5 | Anthropic. Status: v1 design, nothing built or flight-tested yet. All numbers are engineering estimates, not measurements.

## 1. What the launcher must do
Launch a ~500 g, 700 mm balsa flying wing straight and level at a safe speed, on command from the laptop, with an interlock so it cannot fire unless it is loaded and locked.

## 2. Launch physics (estimates)
| Quantity | Value | How |
|---|---|---|
| Wing area (delta, 700 mm span, ~350 mm root chord) | ~0.12 m2 | 0.5 x span x chord |
| Wing loading | ~41 g/dm2 | 500 g / area. High for balsa, so launch speed matters |
| Stall speed | ~9 m/s | assumes CLmax ~0.8 for a flying wing |
| Target exit speed | 12-14 m/s | ~1.3 x stall, motor running |
| Energy delivered (drone 0.5 kg + sled 0.1 kg at 13 m/s) | ~51 J | 0.5 m v^2 |
| Rail length | 1.5 m | gives average ~56 m/s2 (~5.7 g) |
| Bungee energy to store | ~85 J | assumes ~60% efficiency |

Consequence: a bungee peaks higher than its average, so the hook area of the balsa will see roughly 8-10 g briefly. **Reinforce the hook point (plywood or carbon doubler).** Tune by pulling back a little at a time and timing the exit speed on slow-motion phone video over a known distance. Do not trust the 85 J figure until you have measured it.

## 3. Concepts evaluated
- **A. 2020 aluminium rail + printed sled** (the CAD in this folder). Rigid, straight, repeatable, easy to mount a servo latch and limit switch.
- **B. PVC/conduit rail + wood or printed sled.** Cheapest rail. Flexes and wears, less straight.
- **C. Hi-start sling.** Stake, tubing, line, hook. No rail, no station. Fine for a first test of the airframe, but it drifts sideways and cannot be interlocked well.
- **D. Motorized rail (winch or belt).** Best control, but costs and complexity are high. A later upgrade, not a first build.

Scores are 1-5 (5 best), weights in brackets:

| Concept | Cost (20) | Build ease (15) | Launch quality (25) | Repeatability (15) | Safety (10) | Station integration (10) | Upgrade path (5) | **Score /5** |
|---|---|---|---|---|---|---|---|---|
| A 2020 rail + printed sled | 3 | 3 | 5 | 5 | 4 | 5 | 5 | **4.20** |
| B PVC/conduit rail + sled | 5 | 4 | 3 | 3 | 4 | 4 | 3 | **3.75** |
| C Hi-start sling (no rail) | 5 | 5 | 2 | 2 | 3 | 2 | 1 | **3.10** |
| D Motorized rail (winch) | 1 | 1 | 5 | 5 | 3 | 5 | 3 | **3.30** |

**Recommendation: A.** It scores highest and the only thing you pay for beyond B is extrusion and T-nuts. Use C only if you want to test-glide the wing before the rail exists.

## 4. 3D parts (see `cad/launcher.scad`, parametric, mm)
| Part | Purpose |
|---|---|
| `sled` | Rides over the 20x20 rail. Belly hook peg at the CG point, side fins to centre the wing, twin side ears for a symmetric bungee pull, a latch notch where the servo pin drops in |
| `servo_bracket` | Mounts an SG90-size servo to the rail side to hold the sled back under tension |
| `front_stop` | End cap that stops the sled and takes the bungee anchors |
| `rear_post` | Foot that bolts the rail to a base board |

Render STLs: `openscad -D 'PART="sled"' -o sled.stl launcher.scad` (parts: sled, servo_bracket, front_stop, rear_post, assembly).
Print in **PETG**, 4 perimeters, ~40% infill. Avoid PLA for the sled and latch, because PLA creeps under sustained load.

## 5. Materials and parts list
Prices are blank on purpose. They need to be looked up in CAD from real listings, not guessed.
| Item | Spec | Qty | Price (CAD) |
|---|---|---|---|
| 2020 T-slot extrusion | 2 m (cut or buy 1.5-2 m) | 1 | |
| T-nuts + M5 bolts | for brackets and posts | ~20 | |
| Latex surgical tubing | not hardware-store rubber bands | ~3 m | |
| Servo | SG90 or MG90S (MG is metal gear, tougher) | 1 | |
| Microswitch | limit switch, load-interlock | 1-2 | |
| ESP32 dev board | WiFi built in, leaves room to grow | 1 | |
| Cord + carabiner/ring | manual release line | 1 | |
| Base board | plywood or similar, flat | 1 | |
| Plywood or carbon rod | hook-point doubler on the wing | 1 | |
| Filament | PETG | 1 spool | |

## 6. Build and test order
1. Rail + base, no sled. Check it is level and straight.
2. Print sled and run it by hand. Check for binding, then add a little dry lubricant if needed.
3. Add bungee. Pull back and release with a **500 g sandbag in place of the drone** and measure exit speed.
4. Add servo latch and limit switch. Wire to the ESP32.
5. Add the serial `ARM` / `LAUNCH` / `SAFE` commands from the laptop.
6. Only then launch the real airframe, starting at low stretch.

## 7. Safety and legal
- ~85 J of stored energy is a real injury risk. Never stand in line with the bungee. Keep the latch locked while loading.
- Software interlock: `LAUNCH` only works if the limit switch says the sled is seated and locked. Add a **manual pull-pin** that works with the electronics dead.
- Clear at least 30 m downrange. Wear eye protection when loading.
- You are in Canada. Drones over 250 g generally need registration and pilot certification under Transport Canada rules. Check the current rules on their site before flying.

## 8. Error log (this session)
1. **Sled had floating geometry.** A weight-saving slot cut through the base of the hook peg and the bungee ear sat inside the rail opening, so both were disconnected from the body. Found by counting connected solids in the exported STL. Fixed (slots moved, twin ears fused to side walls).
2. **Front stop had a floating bumper boss.** The rail pocket cut 1 mm into it. Fixed (pocket made shallower).
3. **PNG preview failed.** Headless OpenSCAD wrote a 0-byte image because there is no display. No preview image included. Geometry itself is fine.
4. **STLs not committed to git.** They are large ASCII files and are regenerated from the `.scad` with the command above.
5. Minor: OpenSCAD needed `apt-get update` before it would install.
Not verified: fit against a real 2020 extrusion, SG90 hole spacing, and servo throw. Print a test piece first.

## 9. Open questions
- Do you have a 3D printer or access to one? If not, a plywood sled is the fallback.
- ESP32 or Arduino? This design assumes ESP32.
- Is the airframe's real CG location decided yet? The hook peg sits at the CG and needs to move once it is.
