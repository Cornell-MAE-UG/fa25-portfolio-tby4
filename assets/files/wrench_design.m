%% MAE 3270 torque wrench design: hand calculation script
% How to use it:
%   1. Run it. It checks the formulas in wrenchCalc against the handout baseline.
%   2. Add your Granta materials in Section 2. Run it.
%      It maps which handle sizes pass for each material.
%   3. Section 4 holds the chosen design and prints the final summary.
%
% Units everywhere: inches, lbf, psi, psi*sqrt(in), lb/in^3, USD/lb

clear; clc; close all

% Requirements from the handout
req.M     = 600;    % rated torque (in-lbf)
req.a     = 0.04;   % assumed crack depth (in)
req.delta = 1.0;    % minimum load point deflection (in)
req.Xo    = 2.0;    % minimum safety factor, yield or brittle failure
req.XK    = 2.0;    % minimum safety factor, crack growth
req.XS    = 1.5;    % minimum safety factor, fatigue

%% Section 1: check the formulas against the baseline
%               name         E     strength KIC   fatigue rho   cost recycle fresh water   machinability
base = material('M42 Steel', 32e6, 370e3,   15e3, 150e3,  0.29, 6,   'yes',  'acceptable', 'average');
r    = wrenchCalc(req.M, 16, 0.45, 0.5, base, req.a);

names    = {'deflection (in)', 'max stress (ksi)', 'X strength', 'X crack', 'X fatigue'};
yours    = [r.delta, r.sigma/1e3, r.Xo, r.XK, r.XS];
expected = [0.421,   35.56,       10.4, 1.06, 4.22];

fprintf('BASELINE CHECK\n%-18s %10s %10s\n', '', 'yours', 'handout');
allMatch = true;
for i = 1:numel(names)
    if isnan(yours(i))
        note = 'still blank';
    elseif abs(yours(i) - expected(i)) <= 0.01*expected(i)   % within 1 percent
        note = 'ok';
    else
        note = 'DOES NOT MATCH';
    end
    allMatch = allMatch && strcmp(note, 'ok');
    fprintf('%-18s %10.3f %10.3f   %s\n', names{i}, yours(i), expected(i), note);
end
if ~allMatch
    fprintf('\nFix the formulas in wrenchCalc before going on.\n');
    return
end
fprintf('\nAll five match the handout.\n');

%% Section 2: your candidate materials
% Copy the commented line once per material, uncomment it, and replace
% every ? with your Granta value. Strength is yield if the material is
% ductile, ultimate if it is brittle. Fatigue is at 1e5 cycles, R = -1.
% Watch the units: 1 ksi = 1000 psi, and 1 ksi*sqrt(in) = 1.10 MPa*sqrt(m).

mats = {};
% PH 13-8Mo H1000 from Granta EduPack 2026 R1. Low end of each range for strength, KIC and
% fatigue (fatigue read from the 1e5 cycle point of the chart), middle for E, rho and price.
mats{end+1} = material('PH 13-8Mo H1000', 29e6, 190e3, 79.2e3, 107e3, 0.279, 3.73, 'yes', 'excellent', 'poor (26 sfm)');
%                         name  E  strength KIC fatigue rho cost recycle water machinability
% mats{end+1} = material('?',   ?, ?,       ?,  ?,      ?,  ?,   '?',    '?',  '?');

if isempty(mats)
    fprintf('Next: add your Granta materials in Section 2.\n');
    return
end

%% Section 3: sweep the handle size and map what passes
sweep.L = 18;                          % distance from drive to load (in)
sweep.h = linspace(0.20, 0.70, 101);   % handle width, in the bending direction (in)
sweep.b = linspace(0.20, 1.00, 101);   % handle thickness (in)

cPass = [204 227 253]/255;  cDefl = [37 125 224]/255;  cStrength = [244 114 48]/255;
ink   = [25 25 25]/255;     ink2  = [102 102 102]/255;

fig = figure('Name', 'Design map', 'Color', 'w', 'Position', [100 100 1000 560]);
try theme(fig, 'light'); catch, end    % older MATLAB versions have no themes
tl = tiledlayout(fig, 'flow', 'TileSpacing', 'compact');
fprintf('\nSWEEP at L = %.1f in\n', sweep.L);

for m = 1:numel(mats)
    mat = mats{m};
    deflMargin = zeros(numel(sweep.b), numel(sweep.h));   % 1 or more passes
    strMargin  = deflMargin;                              % worst of the three safety factors
    for i = 1:numel(sweep.b)
        for j = 1:numel(sweep.h)
            r = wrenchCalc(req.M, sweep.L, sweep.h(j), sweep.b(i), mat, req.a);
            deflMargin(i,j) = r.delta/req.delta;
            strMargin(i,j)  = min([r.Xo/req.Xo, r.XK/req.XK, r.XS/req.XS]);
        end
    end
    pass = deflMargin >= 1 & strMargin >= 1;

    % Which safety factor runs out first (same for every size, since all scale with stress)
    [~, k] = min([r.Xo/req.Xo, r.XK/req.XK, r.XS/req.XS]);
    labels = {'strength', 'crack growth', 'fatigue'};
    fprintf('%-28s %5d of %d sizes pass, limited by %s\n', mat.name, nnz(pass), numel(pass), labels{k});

    ax = nexttile(tl);
    imagesc(ax, sweep.h, sweep.b, double(pass), [0 1]);
    colormap(ax, [1 1 1; cPass]);
    hold(ax, 'on');
    contour(ax, sweep.h, sweep.b, deflMargin, [1 1], 'LineColor', cDefl,     'LineWidth', 2);
    contour(ax, sweep.h, sweep.b, strMargin,  [1 1], 'LineColor', cStrength, 'LineWidth', 2, 'LineStyle', '--');
    set(ax, 'YDir', 'normal', 'Box', 'off', 'XColor', ink2, 'YColor', ink2, 'FontSize', 11);
    title(ax, sprintf('%s (limit: %s)', mat.name, labels{k}), 'Color', ink, ...
        'FontWeight', 'normal', 'Interpreter', 'none');
end
xlabel(tl, 'Handle width h (in)', 'Color', ink);
ylabel(tl, 'Handle thickness b (in)', 'Color', ink);

p(1) = patch(ax, NaN, NaN, cPass, 'EdgeColor', 'none');
p(2) = plot(ax, NaN, NaN, '-',  'Color', cDefl,     'LineWidth', 2);
p(3) = plot(ax, NaN, NaN, '--', 'Color', cStrength, 'LineWidth', 2);
lg = legend(ax, p, {'Passes everything', 'Deflection = 1 in (pass is left/below)', ...
    'Safety factor limit (pass is right/above)'}, 'Orientation', 'horizontal', 'TextColor', ink, 'Box', 'off');
lg.Layout.Tile = 'south';
exportgraphics(fig, 'design_map.png', 'Resolution', 200);

%% Section 4: your design
% These are the dimensions of torque_wrench.step.
pick.mat = 1;     % which material in the list above
pick.L   = 18;    % in
pick.h   = 0.34;  % in
pick.b   = 0.50;  % in

if isnan(pick.h) || isnan(pick.b)
    fprintf('\nNext: choose h and b in Section 4.\n');
    return
end

mat = mats{pick.mat};
r   = wrenchCalc(req.M, pick.L, pick.h, pick.b, mat, req.a);
yn  = {'FAILS', 'ok'};
fprintf('\nYOUR DESIGN: %s, L = %.2f, h = %.3f, b = %.3f in\n', mat.name, pick.L, pick.h, pick.b);
fprintf('load point deflection      %8.3f in    %s\n', r.delta, yn{1 + (r.delta >= req.delta)});
fprintf('max normal stress          %8.2f ksi\n', r.sigma/1e3);
fprintf('safety factor, strength    %8.2f       %s\n', r.Xo, yn{1 + (r.Xo >= req.Xo)});
fprintf('safety factor, crack       %8.2f       %s\n', r.XK, yn{1 + (r.XK >= req.XK)});
fprintf('safety factor, fatigue     %8.2f       %s\n', r.XS, yn{1 + (r.XS >= req.XS)});
fprintf('weight (handle to L only)  %8.2f lb\n', r.weight);
fprintf('material cost              %8.2f USD\n', r.cost);
fprintf('recyclable: %s, fresh water resistance: %s, machinability: %s\n', ...
    mat.recyclable, mat.water, mat.machinability);

%% Functions
function r = wrenchCalc(M, L, h, b, mat, a)
% Hand calculation for one handle size.
%   M torque, L drive to load, h width, b thickness, a crack depth
%   mat.E, mat.strength, mat.KIC, mat.fatigue come from Granta

    % Cantilever clamped at the drive. The load pushes along h, so h is cubed in I.
    I       = b*h^3/12;   % second moment of area of the cross section (in^4)
    P       = M/L;   % force at the load point that makes torque M (lbf)
    r.sigma = M*(h/2)/I;   % largest bending stress in the handle (psi)
    r.delta = P*L^3/(3*mat.E*I);   % deflection at the load point (in)
    K       = 1.12*r.sigma*sqrt(pi*a);   % stress intensity of an edge crack of depth a (psi*sqrt(in))
    r.Xo    = mat.strength/r.sigma;   % safety factor for strength
    r.XK    = mat.KIC/K;   % safety factor for crack growth
    r.XS    = mat.fatigue/r.sigma;   % safety factor for fatigue

    r.weight = mat.rho*L*h*b;        % lb
    r.cost   = r.weight*mat.price;   % USD
end

function m = material(name, E, strength, KIC, fatigue, rho, price, recyclable, water, machinability)
    m = struct('name', name, 'E', E, 'strength', strength, 'KIC', KIC, 'fatigue', fatigue, ...
        'rho', rho, 'price', price, 'recyclable', recyclable, 'water', water, 'machinability', machinability);
end
