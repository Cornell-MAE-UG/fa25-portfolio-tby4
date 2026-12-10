---
layout: project
title: "Torque Wrench Design"
description: A 3/8 in drive, horizontally indicating torque wrench rated for 600 in-lbf. I sized it with hand calculations in MATLAB, picked the material in Granta, modeled it in Fusion and checked it with finite element analysis in Ansys.
technologies: MATLAB, Granta EduPack, Autodesk Fusion, Ansys Mechanical
image: /assets/images/wrench-cad.png
cover: /assets/images/covers/torque-wrench.jpg
imagealt: Shaded CAD model of a long, thin torque wrench with a square drive on a round head at one end and a wider flat grip at the other
---

## Overview

This was the final design project for **MAE 3270** (Fall 2026). A horizontally indicating torque wrench reads torque from how far its handle bends. The task was to design a non-ratcheting, 3/8 in drive wrench rated for **600 in-lbf** that:

- deflects **at least 1 in** at the load point at the rated torque (more deflection means a more sensitive, easier to read wrench),
- has a safety factor of **X<sub>o</sub> = 2** against yielding,
- has a safety factor of **X<sub>K</sub> = 2** against crack growth from an assumed **0.04 in** edge crack,
- has a fatigue safety factor of **X<sub>S</sub> = 1.5** for **10<sup>5</sup> cycles** of fully reversed ±600 in-lbf,
- and keeps cost, weight, recyclability, machinability and corrosion resistance in mind.

The upper 0.4 in of the drive is treated as clamped, and the load is a lateral force P = T/L applied at distance L from the drive.

I worked on this project individually.

### Hand calculation model

I modeled the handle as a cantilever clamped at the drive and wrote a MATLAB script ([wrench_design.m]({{ '/assets/files/wrench_design.m' | relative_url }})) to check the baseline and sweep handle sizes and materials. For a handle of width *h* (in the bending direction) and thickness *b*:

```matlab
I       = b*h^3/12;               % second moment of area (in^4)
P       = M/L;                    % load that makes torque M (lbf)
r.sigma = M*(h/2)/I;              % largest bending stress (psi)
r.delta = P*L^3/(3*mat.E*I);      % deflection at the load point (in)
K       = 1.12*r.sigma*sqrt(pi*a);% edge crack stress intensity
r.Xo    = mat.strength/r.sigma;   % strength safety factor
r.XK    = mat.KIC/K;              % crack growth safety factor
r.XS    = mat.fatigue/r.sigma;    % fatigue safety factor
```

Combining the stress and deflection equations gives **δ = 2σL² / (3Eh)**. At a given allowable stress, deflection grows with L² and with σ/E, and shrinks with h. So the best design runs the handle at the highest stress the safety factors allow, uses a material with a high allowable stress relative to its stiffness, and makes the handle long and narrow.

---

## 1. Baseline design

The baseline is an M42 tool steel bar: L = 16 in, h = 0.45 in, b = 0.50 in.

### FEM setup

I imported the course's baseline CAD model (the bar plus the 0.375 in square drive) into Ansys Mechanical and ran a static structural analysis:

- **Material:** M42 steel, linear elastic, E = 32 × 10⁶ psi, ν = 0.29.
- **Boundary condition:** fixed support on the faces of the upper 0.4 in of the drive, matching the handout's clamped assumption.
- **Load:** a 37.5 lbf lateral force on the end face of the bar, 16 in from the drive axis (37.5 lbf × 16 in = 600 in-lbf).
- **Mesh:** tetrahedral elements with a 0.05 in element size. The drive and bar bodies are joined with bonded contacts (the Ansys default).

<figure>
  <img src="{{ '/assets/images/wrench-baseline_bcs.png' | relative_url }}" alt="Ansys model of the baseline bar with the fixed support on the drive (A) and the 37.5 lbf force on the far end of the bar (B)" style="width:100%;">
  <figcaption><b>Figure 1:</b> Baseline loads and boundary conditions. A: fixed support on the upper 0.4 in of the drive. B: 37.5 lbf lateral force on the end of the bar.</figcaption>
</figure>

### Results

| | Hand calculation | Ansys FEM |
|---|---|---|
| Load point deflection | 0.421 in | **0.461 in** |
| Maximum normal stress (anywhere) | 35.56 ksi | **133.8 ksi**, in the drive where the clamp ends |
| Handle stress 1.67 in from the drive | 31.85 ksi (beam theory) | **31.85 ksi** (probe) |
| Strength / crack / fatigue safety factors | 10.4 / **1.06** / 4.22 | |
| Weight / material cost (handle) | 1.04 lb / $6.26 | |

The baseline fails both the deflection requirement and the crack growth requirement.

<figure>
  <img src="{{ '/assets/images/wrench-baseline_deflection.png' | relative_url }}" alt="Ansys directional deformation of the baseline bar, largest at the loaded end" style="width:100%;">
  <figcaption><b>Figure 2:</b> Baseline: deflection in the load direction. The load point moves 0.461 in.</figcaption>
</figure>

<figure>
  <img src="{{ '/assets/images/wrench-baseline_stress.png' | relative_url }}" alt="Ansys maximum principal stress of the baseline bar, with the peak at the drive" style="width:100%;">
  <figcaption><b>Figure 3:</b> Baseline: maximum principal stress. The 133.8 ksi maximum sits on the drive, where the clamped region ends.</figcaption>
</figure>

<figure>
  <img src="{{ '/assets/images/wrench-baseline_probe.png' | relative_url }}" alt="Side view of the baseline stress with a probe reading 31,854 psi on the handle near the drive" style="width:100%;">
  <figcaption><b>Figure 4:</b> Baseline: a probe on the handle, 1.67 in from the drive, reads 31,854 psi. Beam theory gives 31,850 psi at that spot.</figcaption>
</figure>

### Questions

**1. How do the FEM and hand calculated maximum normal stresses compare?**
In the handle they agree almost exactly. At 1.67 in from the drive, the FEM gives 31,854 psi and beam theory gives 31,850 psi. Extrapolating to the drive center gives the hand calculation's 35.56 ksi. The FEM *maximum*, 133.8 ksi, is 3.8 times larger, but it is not in the handle. It sits on the square drive, right where the fixed support ends. Two things beam theory leaves out cause it:
- The drive carries the whole 600 in-lbf as torsion. For a 0.375 in square, that alone is about T / (0.208a³) ≈ 55 ksi of shear, which is also a 55 ksi principal stress.
- The fixed support makes the upper drive faces perfectly rigid, and the baseline has a sharp corner where the drive meets the bar. Both create a stress singularity, so the peak keeps rising as the mesh is refined. It is a modeling artifact, not a stress the part would really see.

**2. How do the FEM and hand calculated displacements compare?**
The FEM deflection, 0.461 in, is about 10% larger than the hand calculation's 0.421 in. The hand calculation assumes the bar is perfectly fixed at the drive center. In the model only the upper 0.4 in of the drive is clamped, so the free 0.1 in of the drive twists under the 600 in-lbf torque, and the joint between the drive and the bar deforms locally. Together they rotate the bar about 0.0025 rad at its root, which adds about 0.04 in at 16 in. Shear deformation is negligible for a bar this slender (L/h ≈ 36).

---

## 2. My design

### Choosing the material and size

The safety factors set the allowable handle stress for each material: σ ≤ S<sub>y</sub>/2, σ ≤ S<sub>f</sub>/1.5, and σ ≤ K<sub>IC</sub>/0.794 (the crack criterion with a = 0.04 in). The baseline's M42 fails the crack criterion because it is very strong but brittle (K<sub>IC</sub> = 15 ksi√in). I looked in Granta EduPack for a tough, corrosion resistant steel with high fatigue strength. That led to **PH 13-8Mo stainless steel in the H1000 condition**. For it, fatigue governs: σ ≤ 107/1.5 = 71 ksi.

I then swept the handle width and thickness at L = 18 in. The blue region of the map below is every size that meets all three safety factors and the 1 in deflection.

<figure>
  <img src="{{ '/assets/images/wrench-design_map.png' | relative_url }}" alt="Feasibility map of handle width h versus thickness b, showing the sizes that meet every requirement" style="width:75%;">
  <figcaption><b>Figure 5:</b> Feasible handle sizes at L = 18 in for PH 13-8Mo H1000. The design uses h = 0.34 in, b = 0.50 in.</figcaption>
</figure>

I chose **L = 18 in, h = 0.34 in, b = 0.50 in**. That gives 1.36 in of deflection while keeping the fatigue safety factor at 1.72, a margin over the required 1.5.

| Hand calculation | Result | Requirement |
|---|---|---|
| Load point deflection | **1.36 in** | ≥ 1 in |
| Maximum normal stress | 62.3 ksi | |
| Strength safety factor X<sub>o</sub> | **3.05** | ≥ 2 |
| Crack growth safety factor X<sub>K</sub> | **3.20** | ≥ 2 |
| Fatigue safety factor X<sub>S</sub> | **1.72** | ≥ 1.5 |

### CAD model

I built the wrench as a single solid (CAD file: [torque_wrench.step]({{ '/assets/files/torque_wrench.step' | relative_url }})). The handle keeps the hand calculation's 0.34 × 0.50 in section from the head to the grip. The head is a Ø1.00 in boss, blended into the handle with R0.75 fillets to avoid a sharp corner. The 0.375 in square drive is 0.50 in tall, with an R0.10 fillet at its base. The grip is a wider 0.75 in pad, 2.75 in long, centered on the 18 in load point so the user's hand lands where the design assumes. The overall length is 20 in.

<figure>
  <img src="{{ '/assets/images/wrench-dimensions.png' | relative_url }}" alt="Dimensioned drawing of the torque wrench: front, side, head and grip views with all key dimensions" style="width:100%;">
  <figcaption><b>Figure 6:</b> Key dimensions, in inches.</figcaption>
</figure>

### Material

**PH 13-8Mo H1000** is a precipitation hardening martensitic stainless steel (about 13% Cr, 8% Ni, 2% Mo, with Al), aged at 1000 °F. It combines very high strength with high fracture toughness and good corrosion resistance, which is exactly the mix this design needs. Properties from Granta EduPack 2026 R1 (low end of each range for strength, toughness and fatigue; mid range for the rest):

| Property | Value |
|---|---|
| Young's modulus, E | 29 × 10⁶ psi |
| Poisson's ratio, ν | 0.285 |
| Yield strength, S<sub>y</sub> | 190 ksi |
| Fracture toughness, K<sub>IC</sub> | 79.2 ksi√in |
| Fatigue strength, 10⁵ cycles, R = −1 | 107 ksi |
| Density | 0.279 lb/in³ |
| Price | $3.73/lb |

### Loads and boundary conditions

<figure>
  <img src="{{ '/assets/images/wrench-design_bcs.png' | relative_url }}" alt="Ansys model of the wrench with the fixed support on the drive (A) and the 33.333 lbf force on the grip (B)" style="width:100%;">
  <figcaption><b>Figure 7:</b> A: fixed support on the upper 0.4 in of the drive (its four sides and top, 0.74 in²). B: 33.333 lbf on the side face of the grip, 1.25 in², centered 18 in from the drive axis. 33.333 lbf × 18 in = 600 in-lbf.</figcaption>
</figure>

The model uses PH 13-8Mo elastic properties (E = 29 × 10⁶ psi, ν = 0.285), a static structural analysis, and a tetrahedral mesh with a 0.05 in element size.

### Maximum normal stress

<figure>
  <img src="{{ '/assets/images/wrench-design_stress_handle.png' | relative_url }}" alt="Side view of the maximum principal stress: highest in the handle near the head, falling toward the grip" style="width:100%;">
  <figcaption><b>Figure 8:</b> Maximum principal stress on the tension side of the handle. It falls off linearly from the head to the grip, as beam theory predicts. A probe 1.94 in from the drive reads 55,575 psi; beam theory gives 55,570 psi.</figcaption>
</figure>

<figure>
  <img src="{{ '/assets/images/wrench-design_stress_peak.png' | relative_url }}" alt="Close up of the drive and head showing the stress peak where the clamp ends and probes below it" style="width:100%;">
  <figcaption><b>Figure 9:</b> Close up of the drive and head. The 75.9 ksi maximum sits on the line where the clamp ends. Just below it, the drive reads 35–38 ksi. The highest stress in the handle is 61,160 psi, where the head blend meets the handle.</figcaption>
</figure>

<figure>
  <img src="{{ '/assets/images/wrench-design_deflection.png' | relative_url }}" alt="Ansys deflection of the wrench in the load direction, with a probe reading 1.2785 in at the load point" style="width:100%;">
  <figcaption><b>Figure 10:</b> Deflection in the load direction. At the load point (18 in from the drive) it is 1.28 in.</figcaption>
</figure>

### FEM results summary

| | Hand calculation | Ansys FEM |
|---|---|---|
| Load point deflection | 1.36 in | **1.28 in** (passes ≥ 1 in) |
| Highest stress in the handle | 62.3 ksi | **61.2 ksi**, where the head meets the handle |
| Maximum normal stress (anywhere) | 62.3 ksi | **75.9 ksi**, on the drive where the clamp ends |
| Sensitivity | 0.227 in per 100 in-lbf | **0.213 in per 100 in-lbf** |

| Safety factor | From hand calc (62.3 ksi) | From FEM handle peak (61.2 ksi) | At the clamp edge peak (75.9 ksi) |
|---|---|---|---|
| Strength, X<sub>o</sub> ≥ 2 | 3.05 | 3.11 | 2.50 |
| Crack growth, X<sub>K</sub> ≥ 2 | 3.20 | 3.26 | 2.63 |
| Fatigue, X<sub>S</sub> ≥ 1.5 | 1.72 | 1.75 | 1.41 |

**Deflection.** The FEM gives 6% less deflection than the hand calculation. The hand calculation treats the whole 18 in as the thin 0.34 × 0.50 in section. In the CAD model, the first 0.85 in is the much stiffer head and blend, right where the bending moment is largest. That stiffening outweighs the extra twist of the unclamped part of the drive, which made the baseline FEM deflect more than its hand calculation. The design still beats the 1 in requirement by 28%, and it is 2.8 times as sensitive as the baseline (0.461 in at 600 in-lbf).

**Stress.** In the handle, the FEM matches beam theory to within 2%, and the hand calculation is slightly conservative. The 75.9 ksi maximum is a single point on the edge of the fixed support, where the model holds the drive perfectly rigid. Like the baseline's 133.8 ksi, it is a singularity that grows with mesh refinement: 0.05 in below that edge the drive is only at 35–38 ksi. The real highest stress is the 61.2 ksi in the handle, and there all three safety factors pass. If the clamp edge value were real, the fatigue safety factor would be 1.41, just under 1.5. The next step would be to model the socket as contact instead of a rigid clamp and run a mesh convergence study. Adding a small chamfer at the top of the drive, as real sockets have, would also help.

### Weight, cost and sustainability

| | My design | Baseline |
|---|---|---|
| Weight, handle only (L × h × b) | 0.85 lb | 1.04 lb |
| Material cost, handle only | $3.18 | $6.26 |
| Weight, full CAD model (4.27 in³) | **1.19 lb** | |
| Material cost, full CAD model | **$4.44** | |
| Recyclable | **Yes** | Yes |
| Fresh water corrosion resistance | **Excellent** | Acceptable |
| Machinability | **Poor** | Average |

The handle is lighter and cheaper than the baseline's, and stainless steel does not need plating or paint to resist rust. The trade-off is machinability: PH 13-8Mo is hard on cutting tools, so it should be machined in the soft, solution treated condition and aged to H1000 afterwards. Forging the blank close to shape would cut machining further.

---

## 3. Reflection

**1. What other environmental, economic, safety or aesthetic factors would I consider for a product I was going to make and sell?**
Accuracy and calibration come first: a torque wrench has to meet standards such as ISO 6789 or ASME B107 and stay accurate over its life. I would also consider ergonomics (grip comfort, how easy the scale is to read), safety when the wrench is misused or overloaded (it should bend visibly before it breaks), and the cost of the whole process, not just the bar stock: forging, machining, heat treatment, finishing, calibration and packaging. Environmentally, I would look at the energy used in heat treatment and at end of life recycling. Appearance, finish and branding matter for selling it.

**2. What additional information, knowledge and skills would I need to fully design, cost and manufacture this wrench?**
I would need the relevant standards and the socket interface dimensions (ISO 1174), the details of the indicator beam and scale, and real loading conditions such as contact between the socket and drive and misuse loads. I would need better FEM skills (contact modeling, mesh convergence), manufacturing knowledge (forging, machining PH stainless, heat treatment, tolerancing), and real cost data from suppliers and machine shops rather than a database average. I would also need to know how to test and calibrate prototypes.

**3. Beyond Google and AI, how would I acquire this knowledge and where would I find the information?**
I would start with the standards themselves and reference books through the Cornell library, such as the ASM Handbooks for heat treating and machining data and textbooks on mechanical behavior of materials. I would get datasheets from steel producers, and talk to machinists, technicians and experienced engineers, who know what actually works on the shop floor. I would take apart existing torque wrenches to see how they are made, ask shops for quotes, and build and test prototypes to check my analysis.

**4. Why is lifelong learning essential for engineers, and how will I approach it?**
This project used tools and methods (Granta, Ansys, Fusion, scripting) that go beyond what any single course covers, and those tools, materials and standards keep changing. Engineers are responsible for designs that people rely on, so we have to keep our knowledge current. I plan to keep learning through hands-on projects, by reading technical literature and standards in my field, by asking more experienced engineers for feedback, and by taking courses and certifications when my work calls for new skills.
