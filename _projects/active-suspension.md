---
layout: project
title: "Active Suspension for a Toyota Prius"
description: A quarter-car model of a Prius suspension. I analyzed the stock (passive) suspension with transfer functions and Bode plots to find which bumps and driving speeds feel the worst, which set the target for our team's active controller.
technologies: MATLAB, Transfer Functions, Bode Plots, PID Control
image: /assets/images/suspension-quarter-car.jpg
cover: /assets/images/covers/active-suspension.jpg
---

## Overview

This was the final group project for **MAE 3260: System Dynamics** (Fall 2026). Our team (Finn Woods, Daniel Han and me) modeled one corner of a Toyota Prius as a quarter-car system and designed an active suspension controller for it. We focused on large, slow bumps like speed humps, since those feel the worst to drive over.

**My part:** analyze the stock (passive) suspension in the frequency domain before any controller was added. The goal was to find which bumps the car passes on to the driver, and at what driving speed it feels the worst, so the controller had a clear target.

<figure>
  <img src="{{ '/assets/images/suspension-quarter-car.jpg' | relative_url }}" alt="Quarter-car suspension model" style="width:55%;">
  <figcaption><b>Figure 1:</b> Quarter-car model. x2 is the car body, x1 is the wheel and g is the road. The spring k2 and damper b form the suspension, k1 is the tire, and f is the active control force.</figcaption>
</figure>

## Parameter Values

Exact spring and damper values for a Prius aren't public, so we built the model from published weights and typical ranges for passenger cars. Daniel did the research. I turned it into values for one corner of the car:

| Parameter | Value | How we got it |
|---|---|---|
| Sprung mass (body, one corner) | 319 kg | (1425 kg total - 150 kg unsprung) / 4 |
| Unsprung mass (wheel) | 37.5 kg | 150 kg / 4 |
| Spring stiffness | 30,000 N/m | Middle of the 20,000 to 40,000 N/m range |
| Tire stiffness | 300,000 N/m | Estimate, 10 times the spring |
| Damper | 3500 N*s/m | Middle of the 3000 to 4000 N*s/m range (damping ratio about 0.57) |
| Speed hump | 3.66 m long, 0.089 m tall | Standard 12 ft hump, 3 to 4 in tall (FHWA) |
| Travel limits | 100 mm compression, 40 mm extension | Typical car suspension travel |

<figure>
  <img src="{{ '/assets/images/suspension-values.jpg' | relative_url }}" alt="Handwritten parameter values" style="width:55%;">
  <figcaption><b>Figure 2:</b> My notes on the parameter values.</figcaption>
</figure>

## Transfer Function, Zero and Poles

I did a force balance on the two masses and turned it into a transfer function from road height to body height:

```
G(s) = Zs/Zr = kt(bs s + ks) / [ ms mu s^4 + bs(ms + mu) s^3 + (ms(ks + kt) + mu ks) s^2 + bs kt s + ks kt ]

     = (87,843 s + 752,941) / (s^4 + 104.3 s^3 + 8894 s^2 + 87,843 s + 752,941)
```

Then I found the zero and poles and rewrote it in Bode form:

```
G(s) = (s/8.57 + 1) / [ (s^2/95.89 + s/9.55 + 1)(s^2/7852 + s/83.3 + 1) ]
```

| Part | Location | Natural frequency | Damping ratio |
|---|---|---|---|
| Gain | K = 1 (0 dB) | none | none |
| Damper zero | s = -ks/bs = -8.57 | 8.57 rad/s | none |
| Body bounce poles | -5.02 +/- 8.41j | 9.79 rad/s (1.56 Hz) | 0.51 |
| Wheel hop poles | -47.1 +/- 75.0j | 88.6 rad/s (14.1 Hz) | 0.53 |

<figure>
  <img src="{{ '/assets/images/suspension-calcs.jpg' | relative_url }}" alt="Equations of motion, transfer function, zero and poles" style="width:48%; vertical-align:top;">
  <img src="{{ '/assets/images/suspension-bode-form.jpg' | relative_url }}" alt="Bode form, peak and worst speed" style="width:48%; vertical-align:top;">
  <figcaption><b>Figure 3:</b> Equations of motion, transfer function, zero and poles (left). Bode form, peak and worst speed (right).</figcaption>
</figure>

## Bode Plot

To sketch the Bode plot by hand, I drew each part on its own and added them up:

- **Zero (green):** rises 20 dB/dec from 8.57 rad/s and adds +90 deg of phase.
- **Body and wheel pole pairs (purple and orange):** each falls 40 dB/dec from its corner and takes away 180 deg of phase.
- **Phase:** each part ramps over two decades (corner/10 to corner x 10), so the total ends at +90 - 180 - 180 = -270 deg.

<figure>
  <img src="{{ '/assets/images/suspension-bode.jpg' | relative_url }}" alt="Hand-drawn Bode plot of the passive suspension" style="width:75%;">
  <figcaption><b>Figure 4:</b> Hand-drawn Bode plot: zero, body pole pair, wheel pole pair, their sum (blue) and the exact MATLAB curve (red dashed).</figcaption>
</figure>

The blue sum follows the exact MATLAB curve closely:

- **Slow bumps:** the gain is 1, so the body just moves with the road.
- **Peak:** the gain tops out at **1.53 (+3.7 dB) at 8.54 rad/s**. The body poles alone barely peak, since 1/(2 x 0.51) = 0.98. The peak comes from the damper zero sitting just below them, which adds about 3 dB: 1.41 x 1.08 = 1.53.
- **Fast bumps:** after the peak, the gain falls at -20 dB/dec to 0.126 at the wheel hop frequency, then at -60 dB/dec. Fast bumps barely reach the body.

## Worst Driving Speed

To turn this into something a driver would notice, I treated a speed hump as half of a sine wave, so its frequency is f = v/(2L). The peak at 8.54 rad/s (1.36 Hz) then happens at:

```
v = 2Lf = 2(3.66 m)(1.36 Hz) = 9.94 m/s, about 22 mph
```

Speed humps are designed to slow cars to about 15 to 20 mph, so the stock suspension bounces the most right around the speed people actually drive over them. A Bode plot assumes a steady wave, so I also checked it with a time simulation of one hump at 22 mph. The suspension stretched about 6 cm (past the 4 cm limit) and the body saw a peak acceleration of about 9 m/s^2. That gave the controller its target: the body bounce range around 8 to 10 rad/s.

## Team Result: Active Controller

My teammates tuned a PID controller on body height (kp = 33,000, kd = 8,000, ki = 1,000) for that 22 mph worst case:

- **Suspension travel:** cut to a little over 2 cm, so it no longer bottoms out.
- **Peak acceleration at 22 mph:** dropped from about 9 to about 6 m/s^2.
- **At 5 mph:** peak acceleration went from 1.81 m/s^2 (passive) to 0.73 m/s^2.

<figure>
  <img src="{{ '/assets/images/suspension-passive-accel.jpg' | relative_url }}" alt="Passive body acceleration over a speed hump" style="width:48%; vertical-align:top;">
  <img src="{{ '/assets/images/suspension-active-accel.jpg' | relative_url }}" alt="Active body acceleration over a speed hump" style="width:48%; vertical-align:top;">
  <figcaption><b>Figure 5:</b> Body acceleration over a large speed hump at 22 mph: passive (left) vs. with the PID controller (right). Simulations by my teammates.</figcaption>
</figure>

## Takeaways

- **Sketching by parts works.** Drawing the zero and each pole pair on their own, then adding them, got within a few dB of the exact MATLAB curve.
- **A peak doesn't always mean low damping.** With a damping ratio of about 0.5, the body poles alone barely peak. Here the bump came from the damper zero sitting right next to them.
- **Units make it useful.** Converting rad/s to Hz to mph turned a Bode plot into a clear statement: the car feels worst at about 22 mph over a speed hump.
- **Check frequency results in time.** A Bode plot assumes a steady wave, but a speed hump is a single bump, so the time simulation was needed to compare against the travel limits.
