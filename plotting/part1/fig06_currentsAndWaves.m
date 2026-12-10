%% Fig 6: maximum warp tension of the surface-floated Gen-Sbs and Gen-Dbs under currents alone
% (A, statics, 35 m) and waves alone (B, 35 m, no current).
clear; close all;

depth_wave = 35;

% Currents only (results/currentsOnly.csv, from analysis/currentsOnly.py)
resultsDir = fullfile(fileparts(fileparts(fileparts(mfilename('fullpath')))), 'results');
dfc = readtable(fullfile(resultsDir, 'currentsOnly.csv'), 'TextType', 'string');
dfc.maxTension = dfc.maxTension / 1000;
dfc.currentSpeed = dfc.currentSpeed * 100;   % m/s -> cm/s

dfcSingle = dfc(dfc.design == "gensbs", :);
dfcSingle_c00 = sortrows(dfcSingle(dfcSingle.currentDirection == 0.0, :), 'currentSpeed');
dfcSingle_c45 = sortrows(dfcSingle(dfcSingle.currentDirection == 45.0, :), 'currentSpeed');
dfcSingle_c90 = sortrows(dfcSingle(dfcSingle.currentDirection == 90.0, :), 'currentSpeed');

dfcDouble = dfc(dfc.design == "gendbs", :);
dfcDouble_c00 = sortrows(dfcDouble(dfcDouble.currentDirection == 0.0, :), 'currentSpeed');
dfcDouble_c45 = sortrows(dfcDouble(dfcDouble.currentDirection == 45.0, :), 'currentSpeed');
dfcDouble_c90 = sortrows(dfcDouble(dfcDouble.currentDirection == 90.0, :), 'currentSpeed');

fprintf('Current data - Single: %d records, Double: %d records\n', height(dfcSingle), height(dfcDouble));

% Waves only: surface runs at depth_wave with no current
dfSingle = readtable(fullfile(resultsDir, 'tension_gensbs.csv'), 'TextType', 'string');
dfDouble = readtable(fullfile(resultsDir, 'tension_gendbs.csv'), 'TextType', 'string');
dfSingle.maxTension = dfSingle.maxTension / 1000;
dfDouble.maxTension = dfDouble.maxTension / 1000;
dfSingle = dfSingle(dfSingle.currentSpeed == 0 & dfSingle.waterDepth == depth_wave & dfSingle.submergence == "surface", :);
dfDouble = dfDouble(dfDouble.currentSpeed == 0 & dfDouble.waterDepth == depth_wave & dfDouble.submergence == "surface", :);

dfSingle_w00 = dfSingle(dfSingle.waveDirection == 0, :);
dfSingle_w45 = dfSingle(dfSingle.waveDirection == 45, :);
dfSingle_w90 = dfSingle(dfSingle.waveDirection == 90, :);

dfDouble_w00 = dfDouble(dfDouble.waveDirection == 0, :);
dfDouble_w45 = dfDouble(dfDouble.waveDirection == 45, :);
dfDouble_w90 = dfDouble(dfDouble.waveDirection == 90, :);

fprintf('Wave data - Single: %d records, Double: %d records\n', height(dfSingle), height(dfDouble));

% Color scheme and labels (RGB triplets)
P = okabeItoPalette();
colors_in = P.dir;       % 0 deg blue #0072B2, 45 deg orange #E69F00, 90 deg bluish green #009E73
% Legend group headers and the per-direction entries listed beneath each one
header_Single = "Gen-Sbs";
header_Double = "Gen-Dbs";
labels_wave    = ["Wave direction: 0°", "Wave direction: 45°", "Wave direction: 90°"];
labels_current = ["Current direction: 0°", "Current direction: 45°", "Current direction: 90°"];

% Create figure with 2 subplots
fig = figure('Position', [40 40 700 830]);

% ===== ROW 1: Line plots of current data =====
ax_current = subplot(2, 1, 1);
hold on;

data_arrays_currentSingle = {dfcSingle_c00, dfcSingle_c45, dfcSingle_c90};
data_arrays_currentDouble = {dfcDouble_c00, dfcDouble_c45, dfcDouble_c90};

h_currentSingle = gobjects(1, 3);
h_currentDouble = gobjects(1, 3);

for i = 1:3
    dfc_active_Single = data_arrays_currentSingle{i};
    xSingle = dfc_active_Single.currentSpeed;
    ySingle = dfc_active_Single.maxTension;
    h_currentSingle(i) = plot(xSingle, ySingle, '-', 'Color', colors_in(i,:), 'LineWidth', 2, 'MarkerSize', 5);
end
for i = 1:3
    dfc_active_Double = data_arrays_currentDouble{i};
    xDouble = dfc_active_Double.currentSpeed;
    yDouble = dfc_active_Double.maxTension;
    h_currentDouble(i) = plot(xDouble, yDouble, '--', 'Color', colors_in(i,:), 'LineWidth', 2, 'MarkerSize', 5);
end

xlabel('Current speed (cm·s⁻¹)', 'FontSize', 11);
ylabel('Max. warp tension (te-f)', 'FontSize', 11);
title({'Effect of water currents (no waves) on max. warp tensions of surface-floated farming systems'}, 'FontSize', 10.5, 'fontweight', 'normal');
% Grouped legend: header, three directions, blank spacer, header, three directions
[h_leg_current, lbl_leg_current] = groupedLegendEntries(ax_current, ...
    {header_Single, header_Double}, ...
    {h_currentSingle, h_currentDouble}, ...
    {labels_current, labels_current});
legend(ax_current, h_leg_current, lbl_leg_current, ...
       'FontSize', 10, 'Location', 'northwest', 'NumColumns', 1,'box','off','fontname', 'Arial');
grid off;
ax_current.Box = 'off';
ax_current.XAxis.Color = 'k';
ax_current.YAxis.Color = 'k';

% ===== ROW 2: Scatter plot of wave data =====
ax_wave = subplot(2, 1, 2);
hold on;

data_arrays_wave_Single = {dfSingle_w00, dfSingle_w45, dfSingle_w90};
data_arrays_wave_Double = {dfDouble_w00, dfDouble_w45, dfDouble_w90};

% Still water (H = 0): static tension with no current
staticSingle = unique(dfcSingle.maxTension(dfcSingle.currentSpeed == 0));
staticDouble = unique(dfcDouble.maxTension(dfcDouble.currentSpeed == 0));

fprintf('Static tension at %g m - Single: %.3f, Double: %.3f\n', ...
        depth_wave, staticSingle, staticDouble);

h_waveSingle = gobjects(1, 3);
h_waveDouble = gobjects(1, 3);

for i = 1:3
    % ===== Single Design =====
    df_active_Single = data_arrays_wave_Single{i};
    x_Single = df_active_Single.waveHeight;
    y_Single = df_active_Single.maxTension;

    % Calculate mean tension for each waveHeight
    [unique_heights_Single, ~, idx_Single] = unique(x_Single);
    mean_tension_Single = zeros(length(unique_heights_Single), 1);
    bounds_min_Single = zeros(length(unique_heights_Single), 1);
    bounds_max_Single = zeros(length(unique_heights_Single), 1);

    for j = 1:length(unique_heights_Single)
        mask = idx_Single == j;
        mean_tension_Single(j) = mean(y_Single(mask));
        bounds_min_Single(j) = min(y_Single(mask));
        bounds_max_Single(j) = max(y_Single(mask));
    end

    % Plot mean line (solid for single), anchored at the still-water point
    h_waveSingle(i) = plot([0; unique_heights_Single], [staticSingle; mean_tension_Single], ...
         '-', 'Color', colors_in(i,:), 'LineWidth', 2.5, 'MarkerSize', 6);

    % % Plot min/max bounds as thin lines
    % plot(unique_heights_Single, bounds_min_Single, '-', 'Color', colors_in(i,:), 'LineWidth', 0.5, ...
    %      'HandleVisibility', 'off');
    % plot(unique_heights_Single, bounds_max_Single, '-', 'Color', colors_in(i,:), 'LineWidth', 0.5, ...
    %      'HandleVisibility', 'off');

    % ===== Double Design =====
    df_active_Double = data_arrays_wave_Double{i};
    x_Double = df_active_Double.waveHeight;
    y_Double = df_active_Double.maxTension;

    if height(df_active_Double) > 0
        % Calculate mean tension for each waveHeight
        [unique_heights_Double, ~, idx_Double] = unique(x_Double);
        mean_tension_Double = zeros(length(unique_heights_Double), 1);
        bounds_min_Double = zeros(length(unique_heights_Double), 1);
        bounds_max_Double = zeros(length(unique_heights_Double), 1);

        for j = 1:length(unique_heights_Double)
            mask = idx_Double == j;
            mean_tension_Double(j) = mean(y_Double(mask));
            bounds_min_Double(j) = min(y_Double(mask));
            bounds_max_Double(j) = max(y_Double(mask));
        end

        % Plot mean line (dashed for double), anchored at the still-water point
        h_waveDouble(i) = plot([0; unique_heights_Double], [staticDouble; mean_tension_Double], ...
             '--', 'Color', colors_in(i,:), ...
             'LineWidth', 2.5, 'MarkerSize', 6);

        % % Plot min/max bounds as thin lines
        % plot(unique_heights_Double, bounds_min_Double, '--', 'Color', colors_in(i,:), 'LineWidth', 0.5, ...
        %      'HandleVisibility', 'off');
        % plot(unique_heights_Double, bounds_max_Double, '--', 'Color', colors_in(i,:), 'LineWidth', 0.5, ...
        %      'HandleVisibility', 'off');
    end
end

xlabel('Wave condition (height H, period T)', 'FontSize', 11);
ylabel('Max. warp tension (te-f)', 'FontSize', 11);
title({'Effect of waves (no currents) on max. warp tensions of surface-floated farming systems'}, 'FontSize', 10.5, 'fontweight', 'normal');

% Same grouped-legend template as the current subplot, but wave directions
[h_leg_wave, lbl_leg_wave] = groupedLegendEntries(ax_wave, ...
    {header_Single, header_Double}, ...
    {h_waveSingle, h_waveDouble}, ...
    {labels_wave, labels_wave});
legend(ax_wave, h_leg_wave, lbl_leg_wave, ...
       'FontSize', 10, 'Location', 'northwest', 'NumColumns', 1,'box','off','fontname', 'Arial');
grid off;
ax_wave.Box = 'off';
ax_wave.XAxis.Color = 'k';
ax_wave.YAxis.Color = 'k';

% x-axis: three rows under each tick - wave height H, period T and steepness H/L, with the
% wavelength L from linear dispersion at depth_wave. Still water is H = 0.
wave_heights = unique(dfSingle_w00.waveHeight);
wave_periods = zeros(size(wave_heights));
for i = 1:length(wave_heights)
    idx = find(dfSingle_w00.waveHeight == wave_heights(i), 1);
    wave_periods(i) = dfSingle_w00.wavePeriod(idx);
end
L = arrayfun(@(T) linearWavelength(T, depth_wave), wave_periods);
steep = wave_heights ./ L;
fprintf('Wave steepness H/L, linear dispersion (g = 9.81 m/s2) at water depth %g m:\n', depth_wave);
for i = 1:length(wave_heights)
    fprintf('  H = %4.1f m  T = %5.1f s  L = %6.1f m  H/L = %.4f\n', ...
            wave_heights(i), wave_periods(i), L(i), steep(i));
end

xt = [0; wave_heights];
ax_wave.XTickMode = 'manual';
ax_wave.XTick = xt;
ax_wave.XLim = [0, max(xt)];
ax_wave.XTickLabelMode = 'manual';
ax_wave.XTickLabel = repmat({''}, numel(xt), 1);
ax_wave.YLim = [0 6];
set(ax_wave,'position', [0.0800 0.1150 0.8850 0.3500])
set(ax_current,'position', [0.0800 0.5800 0.8850 0.3650])

rowH = {'0'}; rowT = {char(8211)}; rowS = {'0'};
for i = 1:length(wave_heights)
    rowH{end+1} = sprintf('%g', wave_heights(i));          %#ok<AGROW>
    rowT{end+1} = sprintf('%g', wave_periods(i));          %#ok<AGROW>
    rowS{end+1} = sprintf('%.3f', steep(i));               %#ok<AGROW>
end
yRows = [-0.30 -0.62 -0.94];             % data units below the axis (YLim is 0-6)
rows = {rowH, rowT, rowS};
for r = 1:3
    for i = 1:numel(xt)
        text(ax_wave, xt(i), yRows(r), rows{r}{i}, 'HorizontalAlignment', 'center', ...
             'FontSize', 9, 'FontName', 'Arial', 'Clipping', 'off');
    end
end
heads = {'H (m)', 'T (s)', 'H/L'};
for r = 1:3
    text(ax_wave, -0.12, yRows(r), heads{r}, 'HorizontalAlignment', 'right', ...
         'FontSize', 9, 'FontName', 'Arial', 'FontWeight', 'bold', 'Clipping', 'off');
end
ax_wave.XLabel.Units = 'data';
ax_wave.XLabel.Position = [max(xt) / 2, -1.30, 0];
ax_wave.XLabel.String = sprintf('Wave condition (height H, period T, steepness H/L at %g m depth)', depth_wave);
for axh = [ax_current, ax_wave]
    axh.Title.Units = 'normalized';
    axh.Title.Position(1) = (0.5 - axh.Position(1)) / axh.Position(3);   % centred on the page
end
ax_wave.Title.FontName = 'Arial';
ax_current.Title.FontName = 'Arial';

saveFigures('fig06');



%% Linear-dispersion wavelength: w^2 = g k tanh(k h)
function L = linearWavelength(T, h)
    g = 9.81;
    w = 2 * pi / T;
    k = fzero(@(k) w^2 - g * k * tanh(k * h), [1e-6, 10]);
    L = 2 * pi / k;
end

%% Helper to build a legend with group headers and blank separator rows
function [h, labels] = groupedLegendEntries(ax, headers, handleGroups, labelGroups)
    % MATLAB legends have no native headers, so each header and each blank
    % separator is an invisible NaN line whose only purpose is to occupy a row.
    % Returns the handles and labels in display order for legend(ax, h, labels).
    h = gobjects(1, 0);
    labels = strings(1, 0);

    for g = 1:numel(headers)
        if g > 1
            % Blank row between groups
            h(end+1) = blankLegendEntry(ax);           %#ok<AGROW>
            labels(end+1) = " ";                       %#ok<AGROW>
        end

        % Header row, bold via the default TeX interpreter
        h(end+1) = blankLegendEntry(ax);               %#ok<AGROW>
        labels(end+1) = string(headers{g});    %#ok<AGROW>

        % Members of the group, skipping any series that had no data to plot
        groupHandles = handleGroups{g};
        groupLabels  = labelGroups{g};
        for k = 1:numel(groupHandles)
            if isgraphics(groupHandles(k))
                h(end+1) = groupHandles(k);            %#ok<AGROW>
                labels(end+1) = string(groupLabels(k));%#ok<AGROW>
            end
        end
    end
end

%% Invisible placeholder line used for legend headers and spacers
function hh = blankLegendEntry(ax)
    % HandleVisibility stays 'on' so legend() accepts it as an explicit entry;
    % the NaN data means it draws nothing and does not affect the axis limits.
    hh = plot(ax, NaN, NaN, 'LineStyle', 'none', 'Marker', 'none');
end

