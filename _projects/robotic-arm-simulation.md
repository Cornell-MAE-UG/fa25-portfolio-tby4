---
layout: project
title: 4-DOF Robotic Arm and MuJoCo Simulation
description: I printed and assembled a servo arm, then used MuJoCo to test camera-guided sorting, investigate link interference, and measure placement error.
technologies: Fusion 360, 3D Printing, Python, MuJoCo, NumPy
image: /assets/images/robotic-arm-sort.jpg
cover: /assets/images/covers/robotic-arm.jpg
imagealt: MuJoCo rendering of the servo arm carrying a red sphere toward a sorting tray
---

## From a printed arm to a testable model

I wanted to find out whether a compact servo arm could pick up and sort small objects repeatably. I 3D-printed and assembled the arm, installed its servos, and used the geometry as the starting point for a simulation I could test while the hardware was still being wired. I set the experiment priorities, ran local checks, and reviewed replays. I used Codex to help implement and run the simulation and benchmark code.

An early fit check exposed a gear pair that did not mesh. In Fusion 360, I modeled replacement 34-tooth, module 0.5 spur gears with an M3 clearance bore. The arm has reached mechanical assembly. Powered joint travel, backlash, and gripper force still need to be measured.

## Camera-guided sorting

The MuJoCo arm uses an overhead RGB camera to locate 8, 9, and 10 mm spheres. Reference markers map image coordinates to the table. When markers move out of view, the camera searches a bounded area while the arm stays parked. Inverse kinematics drives the approach, lift, carry, and set-down sequence. The simulator checks table clearance and monitors contact on both gripper pads during the carry.

<figure>
  <video controls playsinline preload="none" poster="{{ '/assets/images/robotic-arm-sort.jpg' | relative_url }}" style="display:block;width:100%;height:auto;">
    <source src="{{ '/assets/videos/robotic-arm-sort.mp4' | relative_url }}" type="video/mp4">
    <a href="{{ '/assets/videos/robotic-arm-sort.mp4' | relative_url }}">Watch the MuJoCo sorting demo</a>
  </video>
  <figcaption>The arm stays parked during camera recovery, then transfers all three spheres in one simulated run.</figcaption>
</figure>

## Debugging a transfer that appeared to pass

In a replay, I spotted the forearm passing through the upper arm even though the transfer completed. The table-contact check could miss collisions between the arm's own links. We reproduced the pose, checked the link geometry, and restricted the solver to the elbow configuration with clearance in the sampled CAD checks.

Two later failures came from the fixture. At the extreme starting offsets, the cube tipped off the source table before the gripper moved. Extending the table by 2 mm on each end along that axis recovered both cases. The final sweep passed **175 of 175 simulated cube poses**, with **0.813 mm** as the largest final horizontal placement error.

## What improved placement

A ridge-regression model used the camera-estimated starting position, sphere size, and sequence stage to choose a small correction to the set-down point. On eight held-out layouts, all four methods sorted all three spheres. Mean final horizontal error was measured over 24 placements per method.

| Set-down method | Mean error |
|---|---:|
| Camera guidance alone | 0.668 mm |
| First learned correction | 0.263 mm |
| Fixed correction per sphere size | 0.121 mm |
| Correction based on the current pickup | **0.057 mm** |

The separate qualification suite produced **22 of 22 expected outcomes**, including 15 completed sorts and seven cases where the arm stopped as intended. These tests establish a simulation baseline for commissioning. The next physical checks are servo calibration, camera alignment, and matching grip behavior on the same fixtures.

Original arm design by Kelton at Build Some Stuff. [Compact Robot Arm on Printables](https://www.printables.com/model/818975-compact-robot-arm-arduino-3d-printed)
