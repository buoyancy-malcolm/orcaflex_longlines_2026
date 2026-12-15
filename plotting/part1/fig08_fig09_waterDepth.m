clear; close all;
% Figs 8 and 9: maximum warp tension of the surface-floated Gen-Sbs and Gen-Dbs
% in 25, 35 and 50 m water depth, 3 m and 7 m waves, 50 cm/s current.

data = prepareDeeperWaterData();
figPosition = [40 40 600 800];
ax1Position = [0.0767 0.5500 0.6150 0.3950];
ax2Position = [0.0767 0.0880 0.6150 0.3950];
lgd1Position = [0.6950 0.5495 0.2850 0.3940];
lgd2Position = [0.6950 0.0875 0.2850 0.3940];
ylabelStr = 'Max. warp tension (te-f)';
yMax = 17;
depthLabels = {'25', '35', '50'};

%% Figure 1: Single backbone, 3m and 7m waves, different depths

figure;
set(gcf,'position',figPosition)

[h01, h451, h901] = subplotBarsGroupedOld(1, 2, data.t1Surface25_3, data.t1Surface35_3, data.t1Surface50_3, data.tens1Surface_3, data.t1Surface25_0, data.t1Surface35_0, data.t1Surface50_0);
axSingle1 = gca;
titleSingle = title('Max. warp tension of surface-floated single backbone (Gen-Sbs) in different depths', 'fontsize', 11, 'fontweight', 'normal', 'fontname', 'Arial');
axSingle1.TitleFontSizeMultiplier = 1.0;
set(axSingle1,'position', ax1Position)
axSingle1.XAxis.FontSize = 10;
set(axSingle1, 'fontname', 'Arial');
ylabel(ylabelStr, 'fontsize', 11, 'fontname', 'Arial');
ylim([0 yMax])
finishPanel(axSingle1, h01, h451, h901, data.tens1Surface_3, yMax, depthLabels, 'Gen-Sbs, 3 m waves');
lgdSingle1 = createWaveLegend(axSingle1, h01, h451, h901, 3, 7.5, lgd1Position);
centreTitle(axSingle1);

[h02, h452, h902] = subplotBarsGroupedOld(2, 2, data.t1Surface25_7, data.t1Surface35_7, data.t1Surface50_7, data.tens1Surface_7, data.t1Surface25_0, data.t1Surface35_0, data.t1Surface50_0);
axSingle2 = gca;
set(axSingle2,'position', ax2Position)
set(axSingle2, 'fontname', 'Arial');
ylabel(ylabelStr, 'fontsize', 11, 'fontname', 'Arial');
ylim([0 yMax])
finishPanel(axSingle2, h02, h452, h902, data.tens1Surface_7, yMax, depthLabels, 'Gen-Sbs, 7 m waves');
lgdSingle2 = createWaveLegend(axSingle2, h02, h452, h902, 7, 12, lgd2Position);

%% Figure 2: Double backbone, 3m and 7m waves, different depths

figure;
set(gcf,'position',figPosition)

% Top subplot: 3m waves
[h02, h452, h902] = subplotBarsGroupedOld(1, 2, data.t2Surface25_3, data.t2Surface35_3, data.t2Surface50_3, data.tens2Surface_3, data.t2Surface25_0, data.t2Surface35_0, data.t2Surface50_0);
axDouble1 = gca;
% Title shortened to match Fig 8 (the old one, '... for small and large waves', ran off the page)
titleDouble = title('Max. warp tension of surface-floated double backbone (Gen-Dbs) in different depths', 'fontsize', 11, 'fontweight', 'normal', 'fontname', 'Arial');
axDouble1.TitleFontSizeMultiplier = 1.0;
set(axDouble1,'position', ax1Position)
axDouble1.XAxis.FontSize = 10;
set(axDouble1, 'fontname', 'Arial');
ylabel(ylabelStr, 'fontsize', 11, 'fontname', 'Arial');
ylim([0 yMax])
finishPanel(axDouble1, h02, h452, h902, data.tens2Surface_3, yMax, depthLabels, 'Gen-Dbs, 3 m waves');
lgdDouble1 = createWaveLegend(axDouble1, h02, h452, h902, 3, 7.5, lgd1Position);
centreTitle(axDouble1);

% Bottom subplot: 7m waves
[h02, h452, h902] = subplotBarsGroupedOld(2, 2, data.t2Surface25_7, data.t2Surface35_7, data.t2Surface50_7, data.tens2Surface_7, data.t2Surface25_0, data.t2Surface35_0, data.t2Surface50_0);
axDouble2 = gca;
set(axDouble2,'position', ax2Position)
set(axDouble2, 'fontname', 'Arial');
ylabel(ylabelStr, 'fontsize', 11, 'fontname', 'Arial');
ylim([0 yMax])
finishPanel(axDouble2, h02, h452, h902, data.tens2Surface_7, yMax, depthLabels, 'Gen-Dbs, 7 m waves');
lgdDouble2 = createWaveLegend(axDouble2, h02, h452, h902, 7, 12, lgd2Position);

saveFigures({'fig08', 'fig09'});


%%%%%%%%%%%%%%%%%%%%%%%%    FUNCTIONS    %%%%%%%%%%%%%%%%%%%%%%%%
function finishPanel(ax, h0, h45, h90, tens_in, yMax, depthLabels, panelName)
grid(ax, 'on')
ax.XGrid = 'off';
addCurrentGroupLabels(ax, yMax - 0.5, 3);
for hh = {h0, h45, h90}
    labelBarBases(ax, hh{1}, depthLabels, 8);
end
end

function centreTitle(ax)
% Centre the title over the whole figure (axes + legend) in normalised units.
ax.Title.Units = 'normalized';
ax.Title.Position(1) = (0.5 - ax.Position(1)) / ax.Position(3);
ax.Title.Position(2) = 1.02;
end

function lgd = createWaveLegend(ax, h0, h45, h90, waveHeight, wavePeriod, position)

sep = plot(nan, nan, 'w', 'Visible', 'off');
headerLine1 = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);
headerLine2 = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);
headerLine3 = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);
headerLine0deg = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);
headerLine45deg = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);
headerLine90deg = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);
currentOnlyLine = plot(nan, nan, 'k-', 'LineWidth', 2.4);

legendHandles = [ ...
    headerLine1, headerLine2, headerLine3, sep, ...
    headerLine0deg, h0(1), h0(2), h0(3), sep, ...
    headerLine45deg, h45(1), h45(2), h45(3), sep, ...
    headerLine90deg, h90(1), h90(2), h90(3), sep, ...
    currentOnlyLine
];

legendStr = {sprintf('Current spd: 50 cm·s^{-1}'), sprintf('\\bf{Wave height:} %g m', waveHeight), ...
             sprintf('\\bf{Wave period:} %g s', wavePeriod), '', ...
             'Current direction: 0°', ' 25 m depth', ' 35 m depth', ' 50 m depth', '', ...
             'Current direction: 45°', ' 25 m depth', ' 35 m depth', ' 50 m depth', '', ...
             'Current direction: 90°', ' 25 m depth', ' 35 m depth', ' 50 m depth', '', ...
             'Currents-only tension'};

lgd = legend(ax, legendHandles, legendStr, 'box', 'off', 'position', position, 'fontsize', 10, 'fontname', 'Arial');
lgd.ItemTokenSize = [12 12];

end


function data = prepareDeeperWaterData()

t1 = loadResults('tension', 'gensbs');
t2 = loadResults('tension', 'gendbs');
t1 = convert2tonnes(t1);
t2 = convert2tonnes(t2);

conditionVector = {"waterDepth == 25", "backboneDepth == 0", "currentSpeed > 0", 'waveHeight == 7'};
t1Surface25_7 = filterFields(t1, conditionVector);
t2Surface25_7 = filterFields(t2,conditionVector);
idx_wave = t1Surface25_7.waveDirection == 0 | t1Surface25_7.waveDirection == 45 | t1Surface25_7.waveDirection == 90;
t1Surface25_7 = filterByIndex(t1Surface25_7, idx_wave);
idx_wave = t2Surface25_7.waveDirection == 0 | t2Surface25_7.waveDirection == 45 | t2Surface25_7.waveDirection == 90;
t2Surface25_7 = filterByIndex(t2Surface25_7, idx_wave);

conditionVector = {"waterDepth == 25", "backboneDepth == 0", "currentSpeed > 0", 'waveHeight == 3'};
t1Surface25_3 = filterFields(t1, conditionVector);
t2Surface25_3 = filterFields(t2,conditionVector);
idx_wave = t1Surface25_3.waveDirection == 0 | t1Surface25_3.waveDirection == 45 | t1Surface25_3.waveDirection == 90;
t1Surface25_3 = filterByIndex(t1Surface25_3, idx_wave);
idx_wave = t2Surface25_3.waveDirection == 0 | t2Surface25_3.waveDirection == 45 | t2Surface25_3.waveDirection == 90;
t2Surface25_3 = filterByIndex(t2Surface25_3, idx_wave);

conditionVector = {"waterDepth == 35", "backboneDepth == 0", "currentSpeed > 0", 'waveHeight == 7'};
t1Surface35_7 = filterFields(t1, conditionVector);
t2Surface35_7 = filterFields(t2, conditionVector);
idx_wave = t1Surface35_7.waveDirection == 0 | t1Surface35_7.waveDirection == 45 | t1Surface35_7.waveDirection == 90;
t1Surface35_7 = filterByIndex(t1Surface35_7, idx_wave);
idx_wave = t2Surface35_7.waveDirection == 0 | t2Surface35_7.waveDirection == 45 | t2Surface35_7.waveDirection == 90;
t2Surface35_7 = filterByIndex(t2Surface35_7, idx_wave);

conditionVector = {"waterDepth == 35", "backboneDepth == 0", "currentSpeed > 0", 'waveHeight == 3'};
t1Surface35_3 = filterFields(t1, conditionVector);
t2Surface35_3 = filterFields(t2,conditionVector);
idx_wave = t1Surface35_3.waveDirection == 0 | t1Surface35_3.waveDirection == 45 | t1Surface35_3.waveDirection == 90;
t1Surface35_3 = filterByIndex(t1Surface35_3, idx_wave);
idx_wave = t2Surface35_3.waveDirection == 0 | t2Surface35_3.waveDirection == 45 | t2Surface35_3.waveDirection == 90;
t2Surface35_3 = filterByIndex(t2Surface35_3, idx_wave);

conditionVector = {"waterDepth == 50", "backboneDepth == 0", "currentSpeed > 0", 'waveHeight == 7'};
t1Surface50_7 = filterFields(t1, conditionVector);
t2Surface50_7 = filterFields(t2,conditionVector);
idx_wave = t1Surface50_7.waveDirection == 0 | t1Surface50_7.waveDirection == 45 | t1Surface50_7.waveDirection == 90;
t1Surface50_7 = filterByIndex(t1Surface50_7, idx_wave);
idx_wave = t2Surface50_7.waveDirection == 0 | t2Surface50_7.waveDirection == 45 | t2Surface50_7.waveDirection == 90;
t2Surface50_7 = filterByIndex(t2Surface50_7, idx_wave);

conditionVector = {"waterDepth == 50", "backboneDepth == 0", "currentSpeed > 0", 'waveHeight == 3'};
t1Surface50_3 = filterFields(t1, conditionVector);
t2Surface50_3 = filterFields(t2,conditionVector);
idx_wave = t1Surface50_3.waveDirection == 0 | t1Surface50_3.waveDirection == 45 | t1Surface50_3.waveDirection == 90;
t1Surface50_3 = filterByIndex(t1Surface50_3, idx_wave);
idx_wave = t2Surface50_3.waveDirection == 0 | t2Surface50_3.waveDirection == 45 | t2Surface50_3.waveDirection == 90;
t2Surface50_3 = filterByIndex(t2Surface50_3, idx_wave);

% Load current-only data (no waves)
conditionVector = {"waterDepth == 25", "backboneDepth == 0", "currentSpeed > 0", 'waveHeight == 0'};
t1Surface25_0 = filterFields(t1, conditionVector);
t2Surface25_0 = filterFields(t2, conditionVector);
conditionVector = {"waterDepth == 35", "backboneDepth == 0", "currentSpeed > 0", 'waveHeight == 0'};
t1Surface35_0 = filterFields(t1, conditionVector);
t2Surface35_0 = filterFields(t2, conditionVector);
conditionVector = {"waterDepth == 50", "backboneDepth == 0", "currentSpeed > 0", 'waveHeight == 0'};
t1Surface50_0 = filterFields(t1, conditionVector);
t2Surface50_0 = filterFields(t2, conditionVector);

% Pad incomplete depth subsets to the full 3x3 (currentDir x waveDir) grid with
% NaN rows so the per-depth series stay aligned for cat/bar. Needed because the
% single-backbone 50 m runs currently only cover 90 deg currents; NaN bars
% simply don't draw. No-op for complete subsets.
t1Surface25_7 = padToFullGrid(t1Surface25_7);
t2Surface25_7 = padToFullGrid(t2Surface25_7);
t1Surface25_3 = padToFullGrid(t1Surface25_3);
t2Surface25_3 = padToFullGrid(t2Surface25_3);
t1Surface35_7 = padToFullGrid(t1Surface35_7);
t2Surface35_7 = padToFullGrid(t2Surface35_7);
t1Surface35_3 = padToFullGrid(t1Surface35_3);
t2Surface35_3 = padToFullGrid(t2Surface35_3);
t1Surface50_7 = padToFullGrid(t1Surface50_7);
t2Surface50_7 = padToFullGrid(t2Surface50_7);
t1Surface50_3 = padToFullGrid(t1Surface50_3);
t2Surface50_3 = padToFullGrid(t2Surface50_3);

t1Surface25_7 = sortByCurrentAndWave(t1Surface25_7);
t2Surface25_7 = sortByCurrentAndWave(t2Surface25_7);
t1Surface25_3 = sortByCurrentAndWave(t1Surface25_3);
t2Surface25_3 = sortByCurrentAndWave(t2Surface25_3);
t1Surface35_7 = sortByCurrentAndWave(t1Surface35_7);
t2Surface35_7 = sortByCurrentAndWave(t2Surface35_7);
t1Surface35_3 = sortByCurrentAndWave(t1Surface35_3);
t2Surface35_3 = sortByCurrentAndWave(t2Surface35_3);
t1Surface50_7 = sortByCurrentAndWave(t1Surface50_7);
t2Surface50_7 = sortByCurrentAndWave(t2Surface50_7);
t1Surface50_3 = sortByCurrentAndWave(t1Surface50_3);
t2Surface50_3 = sortByCurrentAndWave(t2Surface50_3);
t1Surface25_0 = sortByCurrentAndWave(t1Surface25_0);
t2Surface25_0 = sortByCurrentAndWave(t2Surface25_0);
t1Surface35_0 = sortByCurrentAndWave(t1Surface35_0);
t2Surface35_0 = sortByCurrentAndWave(t2Surface35_0);
t1Surface50_0 = sortByCurrentAndWave(t1Surface50_0);
t2Surface50_0 = sortByCurrentAndWave(t2Surface50_0);

tens1Surface_7 = cat(1, t1Surface25_7.maxTension, t1Surface35_7.maxTension, t1Surface50_7.maxTension);
tens1Surface_7 = tens1Surface_7.';
tens2Surface_7 = cat(1, t2Surface25_7.maxTension, t2Surface35_7.maxTension, t2Surface50_7.maxTension);
tens2Surface_7 = tens2Surface_7.';
tens1Surface_3 = cat(1, t1Surface25_3.maxTension, t1Surface35_3.maxTension, t1Surface50_3.maxTension);
tens1Surface_3 = tens1Surface_3.';
tens2Surface_3 = cat(1, t2Surface25_3.maxTension, t2Surface35_3.maxTension, t2Surface50_3.maxTension);
tens2Surface_3 = tens2Surface_3.';

data.t1Surface25_7 = t1Surface25_7;
data.t2Surface25_7 = t2Surface25_7;
data.t1Surface25_3 = t1Surface25_3;
data.t2Surface25_3 = t2Surface25_3;
data.t1Surface35_7 = t1Surface35_7;
data.t2Surface35_7 = t2Surface35_7;
data.t1Surface35_3 = t1Surface35_3;
data.t2Surface35_3 = t2Surface35_3;
data.t1Surface50_7 = t1Surface50_7;
data.t2Surface50_7 = t2Surface50_7;
data.t1Surface50_3 = t1Surface50_3;
data.t2Surface50_3 = t2Surface50_3;
data.t1Surface25_0 = t1Surface25_0;
data.t2Surface25_0 = t2Surface25_0;
data.t1Surface35_0 = t1Surface35_0;
data.t2Surface35_0 = t2Surface35_0;
data.t1Surface50_0 = t1Surface50_0;
data.t2Surface50_0 = t2Surface50_0;
data.tens1Surface_7 = tens1Surface_7;
data.tens2Surface_7 = tens2Surface_7;
data.tens1Surface_3 = tens1Surface_3;
data.tens2Surface_3 = tens2Surface_3;

end


function [h0, h45, h90] = subplotBarsGroupedOld(plot_idx, total_idx, t_25, t_35, t_50, tens_in, tSurface25_0, tSurface35_0, tSurface50_0)

t1_in = t_25;  % for label generation
sz = size(tens_in);

for ff = 1:length(t1_in.test_ID)
    xAxisStr{ff}  = sprintf('%g° currents, %g° waves', t1_in.currentDirection(ff), t1_in.waveDirection(ff));
    xAxisLabel{ff} = sprintf('%g°', t1_in.waveDirection(ff));
end

idx0  = t1_in.currentDirection == 0;
idx45 = t1_in.currentDirection == 45;
idx90 = t1_in.currentDirection == 90;

subplot(total_idx, 1, plot_idx)
hold on

% 0° currents
h0 = bar(categorical(xAxisStr(idx0)), tens_in(idx0, :), 'grouped', 'BarWidth', 0.9);
P = okabeItoPalette();
h0(1).FaceColor = P.dirShades{1}(1,:);
h0(1).FontSize = 10;
if sz(2) > 1, h0(2).FaceColor = P.dirShades{1}(2,:); end
if sz(2) > 2, h0(3).FaceColor = P.dirShades{1}(3,:); end
set(gca,'XTickLabel', xAxisLabel(idx0))
set(gca,'fontsize',10)

% 45° currents
h45 = bar(categorical(xAxisStr(idx45)), tens_in(idx45, :), 'grouped', 'BarWidth', 0.9);
h45(1).FaceColor = P.dirShades{2}(1,:);
if sz(2) > 1, h45(2).FaceColor = P.dirShades{2}(2,:); end
if sz(2) > 2, h45(3).FaceColor = P.dirShades{2}(3,:); end

% 90° currents
h90 = bar(categorical(xAxisStr(idx90)), tens_in(idx90, :), 'grouped', 'BarWidth', 0.9);
h90(1).FaceColor = P.dirShades{3}(1,:);
if sz(2) > 1, h90(2).FaceColor = P.dirShades{3}(2,:); end
if sz(2) > 2, h90(3).FaceColor = P.dirShades{3}(3,:); end

% Add markers for current-only cases (zero waves) with matching speed, direction, and depth
addCurrentOnlyMarkers(h0, h45, h90, t_25, t_35, t_50, tSurface25_0, tSurface35_0, tSurface50_0);

xlabel('Wave direction', 'fontsize', 11, 'fontname', 'Arial');

ax = gca;
ax.FontSize = 10;        % affects y‑axis, title, etc.
ax.XAxis.FontSize = 10;  % explicitly fixes categorical x‑tick labels
set(ax, 'fontname', 'Arial');

end


function S = padToFullGrid(S)
    % Ensure every (currentDirection x waveDirection) combo in {0,45,90}^2
    % exists; append a NaN row (test_ID 'MISSING') for absent combos so the
    % depth series concatenate cleanly and bar() skips them.
    dirs = [0 45 90];
    fields = fieldnames(S);
    for cd = dirs
        for wd = dirs
            if ~any(S.currentDirection == cd & S.waveDirection == wd)
                for f = 1:numel(fields)
                    val = S.(fields{f});
                    if iscell(val)
                        val{end+1} = 'MISSING';
                    elseif isnumeric(val)
                        val(end+1) = NaN;
                    end
                    S.(fields{f}) = val;
                end
                S.currentDirection(end) = cd;
                S.waveDirection(end) = wd;
            end
        end
    end
end


function S = sortByCurrentAndWave(S)
    [~, idx] = sortrows([S.currentDirection(:), S.waveDirection(:)]);
    fields = fieldnames(S);
    for f = 1:numel(fields)
        val = S.(fields{f});
        if iscell(val) || isnumeric(val)
            S.(fields{f}) = val(idx);
        end
    end
end


function S = filterByIndex(S, idx)
    fields = fieldnames(S);
    for f = 1:numel(fields)
        val = S.(fields{f});
        if iscell(val) || isnumeric(val)
            S.(fields{f}) = val(idx);
        end
    end
end


function addCurrentOnlyMarkers(h0, h45, h90, t_25, t_35, t_50, tSurface25_0, tSurface35_0, tSurface50_0)
    t_depths = {t_25, t_35, t_50};
    t_zeros = {tSurface25_0, tSurface35_0, tSurface50_0};
    bar_groups = {h0, h45, h90};
    current_dirs = [0, 45, 90];

    for bg_idx = 1:length(bar_groups)
        h_bars = bar_groups{bg_idx};
        curr_dir = current_dirs(bg_idx);

        for depth_idx = 1:length(t_depths)
            t_test = t_depths{depth_idx};
            t_zero = t_zeros{depth_idx};

            if isempty(t_test.test_ID) || isempty(t_zero.test_ID) || depth_idx > length(h_bars)
                continue;
            end

            % Find tests with matching current direction at this depth
            idx_curr = t_test.currentDirection == curr_dir;
            test_indices = find(idx_curr);

            if isempty(test_indices)
                continue;
            end

            % For each test case at this depth/current direction, check for matching current-only case
            for test_pos = 1:length(test_indices)
                test_idx = test_indices(test_pos);
                current_speed = t_test.currentSpeed(test_idx);
                water_depth = t_test.waterDepth(test_idx);

                % Find matching current-only case with same speed, direction, and depth
                match_idx = find(t_zero.currentSpeed == current_speed & ...
                                 t_zero.currentDirection == curr_dir & ...
                                 t_zero.waterDepth == water_depth);

                if ~isempty(match_idx)
                    bar_obj = h_bars(depth_idx);

                    % Plot the current-only tension value as a horizontal line
                    if ~isempty(bar_obj.XEndPoints) && test_pos <= length(bar_obj.XEndPoints)
                        x_pos = bar_obj.XEndPoints(test_pos);
                        current_only_tension = t_zero.maxTension(match_idx(1));
                        bar_width = 0.45 * abs(h_bars(min(2, numel(h_bars))).XEndPoints(1) - h_bars(1).XEndPoints(1));
                        if bar_width == 0, bar_width = 0.12; end

                        if ~isnan(current_only_tension) && current_only_tension > 0
                            drawCurrentOnlyLine(x_pos, bar_width, current_only_tension);
                        end
                    end
                end
            end
        end
    end
end


%%%%%%%%%%%%%%%%
