# W32-GAMES: THE LOOP LIBRARY & KILL-LIST RUBRIC

> "Mechanics without teaching" was the old failure; "teaching without fun" is the current one.
> The bar is no longer "playable by a stranger" — it is **"a stranger does not want to stop."**

---

## 1. Shadertoy Visual Grammar (No Div-and-Border CSS Games)

Every game on the shelf must own a real **WebGL fragment-shader identity** (zero external textures, 100% procedural):

| Technique | Gameplay Role | Implementation Primitive |
|---|---|---|
| **Domain-Warped FBM** | Living world substrate that breathes with player combo/danger | `fbm(p + fbm(p + vec2(t)))` driven by `u_energy` & `u_combo` |
| **Inigo Quilez Cosine Palettes** | Instant emotional escalation across 30s → 5m phases | `a + b*cos(6.28318*(c*t + d))` interpolated by combo tier |
| **Radial Shockwave Distortion** | Tactile hit-confirm on every pulse/blast/capture | `uv += dir * sin(dist*40.0 - age*18.0) * exp(-dist*4.0) * amp` |
| **SDF Shapes & Smooth-Min (`smin`)** | Organic metaball merging for mycelium, creatures, and bosses | `smin(d1, d2, k)` polynomial smooth union |
| **Feedback-Buffer Trails** | Velocity memory, flow ribbons, ghost afterimages | Ping-pong FBO or alpha-decay trail canvas over WebGL |
| **Marathon Terminal Overlay** | Diegetic lore/chain inspection without breaking immersion | Crisp monospace phosphor-amber/cyan hash receipts on demand |

---

## 2. The 7 High-Retention Loops (30s Hook → 5m Escalation)

1. **MYCELIAL PULSE** *(Built & shipped: `dashboard/static/games/mycelial_pulse.html`)*
   - **Loop:** Steer a bioluminescent spore-swarm through a domain-warped WebGL flow field, chaining nutrient captures to grow a glowing mycelial hash-chain while pulsing parasitic rot-swarms before they sever your root.
   - **30s hook:** Touch first pulsing node → harmonic chime + shockwave + 3 boid spores spawn and tether.
   - **5m escalation:** Rot clusters → Splitter Cores → Overdrive palette shift → Leviathan Rot waves + diegetic upgrades.
2. **VERKLE BREAKOUT (Hash-Chain Ricochet)**
   - **Loop:** Deflect a phase-shifting proof-orb through crystalline SDF blocks where every clean bank-shot extends a cryptographic combo chain and warps the shader gravity field.
3. **SWARM SHEPHERD (Boid Herd vs. Predator)**
   - **Loop:** Attract/repel a 200-boid luminous flock through narrow SDF canyons using dual-polarity magnetic fields, splitting around vortex predators to bank intact herds at the gate.
4. **MARATHON BREACH (Terminal Rhythm-Tactics)**
   - **Loop:** Intercept incoming corrupted packets on a phosphor-green CRT shader grid on the beat; clean parries chain into recursive counter-worms that eat enemy nodes.
5. **CREATURE GARDEN: REBIRTH (Trial Rebuild)**
   - **Loop:** Cross-breed SDF metaball organisms by dragging traits directly onto live bodies in a reactive fluid tank; winning mutations survive predator tides and export as shareable hash-seeds.
6. **THE MOUNTAIN: ASCENT (One-Button Grapple-Flow)**
   - **Loop:** Swing and vault up an infinite procedural monolith with one-button momentum timing, where near-misses charge a solar dash that shatters crumbling ledges.
7. **ENTROPY ENGINE (Zero-Sum Chain Reactor)**
   - **Loop:** Place 3 resonant nodes in a flow field to trigger cascading chain-reaction detonations; every cleared wave mutates one physics law (gravity flip, time-dilate, bounce-split).

---

## 3. The Juice & Diegetic Teaching Law

- **Zero walls of text:** No modal instructions. First target pulses directly under the player's gaze; touching it succeeds in `<3 seconds`.
- **Every input = 3 simultaneous feedbacks:** Visual (WebGL shockwave / particle burst / screen shake) + Temporal (25–45ms hitstop on big hits) + Audio (WebAudio procedural pentatonic synth, zero `.mp3`/`.wav` assets).
- **Escalation clock:** New verb or threat every 45–60 seconds; combo multiplier visibly transforms the shader palette and audio harmonics.
- **Estate metaphors as toys:** Saves/runs live on an inspectable hash chain; creatures grow like mycelium; swarms flock via real boid rules.

---

## 4. The Kill-List Rubric (Independent Judge Lane)

Every existing game in `dashboard/static/games/` is scored **1–10** by a judge lane that did NOT build it:

| Criterion | Weight | Pass Bar |
|---|---|---|
| **Retention Impulse** ("one more run?") | 35% | ≥ 6/10 |
| **Moment-to-Moment Feel** (controls, juice, hitstop, audio) | 30% | ≥ 6/10 |
| **Surprise Density** (escalation, emergent moments per minute) | 20% | ≥ 6/10 |
| **Visual Pull** (real shader identity, readability, motion) | 15% | ≥ 6/10 |

- **Verdict < 6.0/10:** Condemned — write a 1-line fun autopsy and either **kill** or **rebuild from its single best idea**.
- **Final Falsifier:** The operator plays the game for **5 minutes** and does not want to quit = **PASS**. Anything less = rebuild.
