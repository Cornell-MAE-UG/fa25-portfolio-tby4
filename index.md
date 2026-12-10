---
layout: default
title: Tyler Yao
---

<section class="hero wrap">
  <div class="hero-meta">
    <span class="mono">Mechanical Engineering · Class of 2028</span>
    <span class="mono status"><span class="dot"></span>Cornell University</span>
  </div>
  <h1 class="hero-title"><span class="muted">Mechanical engineering student at Cornell.</span> I take designs from CAD models to prototypes that actually work.</h1>
  <div class="hero-links">
    <a class="arrow-link" href="#contact">Contact <span class="arr">→</span></a>
    <a class="arrow-link" href="{{ "/cv/" | relative_url }}">View CV <span class="arr">→</span></a>
  </div>
</section>

<section class="section wrap" id="work">
  <div class="section-head">
    <span class="mono">(001)</span>
    <span class="mono">Selected Work</span>
  </div>
  {% include project-grid.html %}
</section>

<section class="section wrap" id="about">
  <div class="panel-dark">
    <div class="about-grid">
      <div class="about-side">
        <span class="mono">(002)</span>
        <img class="about-photo" src="{{ "/assets/images/profile-pic.jpg" | relative_url }}" alt="Tyler Yao">
      </div>
      <div class="about-body">
        <span class="mono">About</span>
        <p class="about-lead">Hi, I'm Tyler Yao, a junior studying Mechanical Engineering at Cornell University. I'm passionate about hands-on design and building things that actually work — from CAD models to functional prototypes.</p>
    <p class="about-more">At Hanford Tank Waste Operations &amp; Closure (H2C), I worked on data automation and inspection support for robotic tank inspection systems. My projects include a client-sponsored prototype for grape processing, a 3D-printed servo arm with a camera-guided MuJoCo simulation, and a local app that uses forecasts to plan fantasy basketball lineups.</p>
        <a class="arrow-link" href="{{ "/projects/" | relative_url }}">See my projects <span class="arr">→</span></a>
      </div>
    </div>
  </div>
</section>

<section class="section wrap" id="toolkit">
  <div class="section-title">
    <span class="mono">(003)</span>
    <h2>What I work with</h2>
  </div>
  <div class="rows">
    <div class="row">
      <div class="row-label">CAD</div>
      <p class="row-text">SolidWorks (Certified SolidWorks Associate, 2025) and Fusion 360, from part models and assemblies to motion checks and dimensioned drawings.</p>
    </div>
    <div class="row">
      <div class="row-label">Analysis</div>
      <p class="row-text">MATLAB for hand-calculation models and design sweeps, Ansys Mechanical for FEA, Granta EduPack for material selection, and transfer functions and Bode plots for system dynamics.</p>
    </div>
    <div class="row">
      <div class="row-label">Fabrication</div>
      <p class="row-text">CNC, laser cutting, drilling and 3D printing. I build parts from CAD models and iterate prototypes from cardboard to wood to printed parts.</p>
    </div>
    <div class="row">
      <div class="row-label">Mechatronics</div>
      <p class="row-text">Servo integration and a planned Arduino Mega and PCA9685 controller for my 4-DOF arm, along with MuJoCo simulation for camera-guided pick-and-place.</p>
    </div>
    <div class="row">
      <div class="row-label">Data &amp; Automation</div>
      <p class="row-text">Excel and VBA for inspection reporting. Python and SQLite for data pipelines, forecasting, and constrained planning.</p>
    </div>
  </div>
</section>

<section class="section wrap" id="experience">
  <div class="section-title">
    <span class="mono">(004)</span>
    <h2>Experience</h2>
  </div>
  <div class="rows rows-3">
    <div class="row">
      <span class="mono row-when">Summer 2026</span>
      <div class="row-label">Mechanical Engineering Intern</div>
      <p class="row-text">Hanford Tank Waste Operations &amp; Closure (H2C)</p>
    </div>
    <div class="row">
      <span class="mono row-when">Summer 2026</span>
      <div class="row-label">4-DOF Robotic Arm</div>
      <p class="row-text">Personal project with assembled hardware and a qualified MuJoCo simulation</p>
    </div>
    <div class="row">
      <span class="mono row-when">Fall 2025</span>
      <div class="row-label">Spotted Lanternfly Separation System</div>
      <p class="row-text">Client-sponsored design project with Cornell CALS Extension, E&amp;J Gallo Winery and National Grape</p>
    </div>
    <div class="row">
      <span class="mono row-when">Expected 2028</span>
      <div class="row-label">B.S. Mechanical Engineering</div>
      <p class="row-text">Cornell University, Ithaca, NY</p>
    </div>
  </div>
</section>

<section class="section wrap" id="contact">
  <div class="panel-dark">
    <div class="contact-grid">
      <div>
        <span class="mono">(005)</span>
        <h2>Get in touch.</h2>
        <p>I'm always looking to learn more and take on new challenges. Feel free to reach out about my projects or anything you see here.</p>
      </div>
      <dl class="contact-list">
        <div>
          <dt class="mono">Email</dt>
          <dd><a href="mailto:tby4@cornell.edu">tby4@cornell.edu</a></dd>
        </div>
        <div>
          <dt class="mono">School</dt>
          <dd>Cornell University, Ithaca, NY</dd>
        </div>
        <div>
          <dt class="mono">Resume</dt>
          <dd><a href="{{ "/assets/CV.pdf" | relative_url }}">Download CV (PDF)</a></dd>
        </div>
      </dl>
    </div>
  </div>
</section>
