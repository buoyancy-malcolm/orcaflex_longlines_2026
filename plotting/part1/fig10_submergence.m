clear; close all;
% Fig 10: maximum warp tension of Gen-Sbs and Gen-Dbs at the surface and submerged 5 m
% and 10 m, 50 m water depth, 7 m waves, 50 cm/s current.

data = prepareSubmergenceData();
figPosition = [40 40 600 840];
ax1Position = [0.0767    0.5650    0.6150    0.3850];
ax2Position = [0.0767 0.0780 0.6150 0.3850];
lgd1Position = [0.6950    0.5486    0.2900    0.4037];
lgd2Position = [0.6950    0.0500    0.2900    0.4037];
ylabelStr = 'Max. warp tension (te-f)';

figure;
set(gcf,'position',figPosition)



[h01, h451, h901] = subplotBarsGroupedOld(1, 2, data.t1_0mbsl_7, data.tensT1_sub);
ax1 = gca;
titleSingle = title('Max. warp tension of single backbone (Gen-Sbs) at different submergence levels', 'fontsize', 11, 'fontweight', 'normal', 'fontname', 'Arial');
set(ax1,'position', ax1Position)
ax1.XAxis.FontSize = 10;
ylabel('Max. warp tension (te-f)', 'fontsize', 11);
ylim([0 13])
addCurrentOnlyMarkers(h01, h451, h901, data.t1_0mbsl_7, data.t1_5mbsl_7, data.t1_10mbsl_7, data.t1_0mbsl_0, data.t1_5mbsl_0, data.t1_10mbsl_0);
lgd1 = createWaveLegend(ax1, h01, h451, h901,  7, 12, lgd1Position);
finishPanel(ax1, h01, h451, h901, data.tensT1_sub, 13, 'Gen-Sbs');

[h02, h452, h902] = subplotBarsGroupedOld(2, 2, data.t2_0mbsl_7, data.tensT2_sub);
ax2 = gca;
titleDouble = title('Max. warp tension of double backbone (Gen-Dbs) at different submergence levels', 'fontsize', 11, 'fontweight', 'normal', 'fontname', 'Arial');
set(ax2,'position', ax2Position)
ylabel('Max. warp tension (te-f)', 'fontsize', 11);
ylim([0 13])
addCurrentOnlyMarkers(h02, h452, h902, data.t2_0mbsl_7, data.t2_5mbsl_7, data.t2_10mbsl_7, data.t2_0mbsl_0, data.t2_5mbsl_0, data.t2_10mbsl_0);
lgd2 = createWaveLegend(ax2, h02, h452, h902,  7, 12, lgd2Position);
finishPanel(ax2, h02, h452, h902, data.tensT2_sub, 13, 'Gen-Dbs');

saveFigures('fig10');


function finishPanel(ax, h0, h45, h90, tens_in, yMax, panelName)
grid(ax, 'on')
ax.XGrid = 'off';
addCurrentGroupLabels(ax, yMax - 0.45, 3);
for hh = {h0, h45, h90}
    labelBarBases(ax, hh{1}, {'0', '5', '10'}, 6.5);
end
ax.Title.Units = 'normalized';
ax.Title.Position(1) = (0.5 - ax.Position(1)) / ax.Position(3);
ax.Title.Position(2) = 1.02;
end

function lgd = createWaveLegend(ax, h0, h45, h90, waveHeight, wavePeriod, position)

sep = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);
headerLineWaterDepth = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);
headerLineCurrentSpd = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);
headerLineWaveHeight = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);
headerLineWavePeriod = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);
headerLine0deg = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);
headerLine45deg = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);
headerLine90deg = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);
currentOnlyLine = plot(nan, nan, 'k-', 'LineWidth', 2.4);

legendHandles = [ headerLineWaterDepth, headerLineCurrentSpd, headerLineWaveHeight, headerLineWavePeriod, sep, ...
    headerLine0deg, h0(1), h0(2), h0(3), sep, ...
    headerLine45deg, h45(1), h45(2), h45(3), sep, ...
    headerLine90deg, h90(1), h90(2), h90(3), sep, ...
    currentOnlyLine
];

legendStr = {'Water depth: 50 m', 'Current spd: 50 cm·s^{-1}', sprintf('Wave height: %g m', waveHeight), sprintf('Wave period: %g s', wavePeriod), '', ...
             'Current direction: 0°', ' Surface (0)', ' Submerged 5 m', ' Submerged 10 m', '', ...
             'Current direction: 45°', ' Surface (0)', ' Submerged 5 m', ' Submerged 10 m', '', ...
             'Current direction: 90°', ' Surface (0)', ' Submerged 5 m', ' Submerged 10 m', '', ...
             'Currents-only tension'};

lgd = legend(ax, legendHandles, legendStr, 'box', 'off', 'position', position, 'fontsize', 10, 'fontname', 'Arial');
lgd.ItemTokenSize = [12 12];

end

function data = prepareSubmergenceData()

t1 = loadResults('tension', 'gensbs');
t2 = loadResults('tension', 'gendbs');
t1 = convert2tonnes(t1);
t2 = convert2tonnes(t2);

conditionVector = {"waterDepth == 50", "backboneDepth == 0", "currentSpeed > 0", 'waveHeight == 7'};
t1_0mbsl_7 = filterFields(t1, conditionVector);
t2_0mbsl_7 = filterFields(t2, conditionVector);

conditionVector = {"waterDepth == 50", "backboneDepth == -5", "currentSpeed > 0", 'waveHeight == 7'};
t1_5mbsl_7 = filterFields(t1, conditionVector);
t2_5mbsl_7 = filterFields(t2,conditionVector);

conditionVector = {"waterDepth == 50", "backboneDepth == -10", "currentSpeed > 0", 'waveHeight == 7'};
t1_10mbsl_7 = filterFields(t1, conditionVector);
t2_10mbsl_7 = filterFields(t2, conditionVector);

t1_0mbsl_7 = sortByCurrentAndWave(t1_0mbsl_7);
idx_wave = t1_0mbsl_7.waveDirection == 0 | t1_0mbsl_7.waveDirection == 45 | t1_0mbsl_7.waveDirection == 90;
t1_0mbsl_7 = filterByIndex(t1_0mbsl_7, idx_wave);

t2_0mbsl_7 = sortByCurrentAndWave(t2_0mbsl_7);
idx_wave = t2_0mbsl_7.waveDirection == 0 | t2_0mbsl_7.waveDirection == 45 | t2_0mbsl_7.waveDirection == 90;
t2_0mbsl_7 = filterByIndex(t2_0mbsl_7, idx_wave);

t1_5mbsl_7 = sortByCurrentAndWave(t1_5mbsl_7);
idx_wave = t1_5mbsl_7.waveDirection == 0 | t1_5mbsl_7.waveDirection == 45 | t1_5mbsl_7.waveDirection == 90;
t1_5mbsl_7 = filterByIndex(t1_5mbsl_7, idx_wave);

t2_5mbsl_7 = sortByCurrentAndWave(t2_5mbsl_7);
idx_wave = t2_5mbsl_7.waveDirection == 0 | t2_5mbsl_7.waveDirection == 45 | t2_5mbsl_7.waveDirection == 90;
t2_5mbsl_7 = filterByIndex(t2_5mbsl_7, idx_wave);

t1_10mbsl_7 = sortByCurrentAndWave(t1_10mbsl_7);
idx_wave = t1_10mbsl_7.waveDirection == 0 | t1_10mbsl_7.waveDirection == 45 | t1_10mbsl_7.waveDirection == 90;
t1_10mbsl_7 = filterByIndex(t1_10mbsl_7, idx_wave);

t2_10mbsl_7 = sortByCurrentAndWave(t2_10mbsl_7);
idx_wave = t2_10mbsl_7.waveDirection == 0 | t2_10mbsl_7.waveDirection == 45 | t2_10mbsl_7.waveDirection == 90;
t2_10mbsl_7 = filterByIndex(t2_10mbsl_7, idx_wave);

tensT1_sub = cat(1, t1_0mbsl_7.maxTension, t1_5mbsl_7.maxTension, t1_10mbsl_7.maxTension);
tensT1_sub = tensT1_sub.';
tensT2_sub = cat(1, t2_0mbsl_7.maxTension, t2_5mbsl_7.maxTension, t2_10mbsl_7.maxTension);
tensT2_sub = tensT2_sub.';

% Load current-only data (no waves)
conditionVector = {"waterDepth == 50", "backboneDepth == 0", "currentSpeed > 0", 'waveHeight == 0'};
t1_0mbsl_0 = filterFields(t1, conditionVector);
t2_0mbsl_0 = filterFields(t2, conditionVector);
conditionVector = {"waterDepth == 50", "backboneDepth == -5", "currentSpeed > 0", 'waveHeight == 0'};
t1_5mbsl_0 = filterFields(t1, conditionVector);
t2_5mbsl_0 = filterFields(t2, conditionVector);
conditionVector = {"waterDepth == 50", "backboneDepth == -10", "currentSpeed > 0", 'waveHeight == 0'};
t1_10mbsl_0 = filterFields(t1, conditionVector);
t2_10mbsl_0 = filterFields(t2, conditionVector);

data.t1_0mbsl_7 = t1_0mbsl_7;
data.t1_5mbsl_7 = t1_5mbsl_7;
data.t1_10mbsl_7 = t1_10mbsl_7;
data.t2_0mbsl_7 = t2_0mbsl_7;
data.t2_5mbsl_7 = t2_5mbsl_7;
data.t2_10mbsl_7 = t2_10mbsl_7;
data.t1_0mbsl_0 = t1_0mbsl_0;
data.t1_5mbsl_0 = t1_5mbsl_0;
data.t1_10mbsl_0 = t1_10mbsl_0;
data.t2_0mbsl_0 = t2_0mbsl_0;
data.t2_5mbsl_0 = t2_5mbsl_0;
data.t2_10mbsl_0 = t2_10mbsl_0;
data.tensT1_sub = tensT1_sub;
data.tensT2_sub = tensT2_sub;

end


function [h0, h45, h90] = subplotBarsGrouped(plot_idx, t1_in, tens_in)

sz = size(tens_in);

for ff = 1:length(t1_in.test_ID)
    xAxisStr{ff}  = sprintf('%g° currents, %g° waves', t1_in.currentDirection(ff), t1_in.waveDirection(ff));
    xAxisLabel{ff} = sprintf('%g° waves', t1_in.waveDirection(ff));
end

idx0  = t1_in.currentDirection == 0;
idx45 = t1_in.currentDirection == 45;
idx90 = t1_in.currentDirection == 90;

if plot_idx > 2
    plot_idx = plot_idx + 1; 
end

subplot(2, 3, plot_idx)
hold on

% 0° currents
h0 = bar(categorical(xAxisStr(idx0)), tens_in(idx0, :), 'grouped');
P = okabeItoPalette();
h0(1).FaceColor = P.dirShades{1}(1,:);
h0(1).FontSize = 10;
if sz(2) > 1, h0(2).FaceColor = P.dirShades{1}(2,:); end
if sz(2) > 2, h0(3).FaceColor = P.dirShades{1}(3,:); end
set(gca,'XTickLabel', xAxisLabel(idx0))
set(gca,'fontsize',10)

% 45° currents
h45 = bar(categorical(xAxisStr(idx45)), tens_in(idx45, :), 'grouped');
h45(1).FaceColor = P.dirShades{2}(1,:);
if sz(2) > 1, h45(2).FaceColor = P.dirShades{2}(2,:); end
if sz(2) > 2, h45(3).FaceColor = P.dirShades{2}(3,:); end

% 90° currents
h90 = bar(categorical(xAxisStr(idx90)), tens_in(idx90, :), 'grouped');
h90(1).FaceColor = P.dirShades{3}(1,:);
if sz(2) > 1, h90(2).FaceColor = P.dirShades{3}(2,:); end
if sz(2) > 2, h90(3).FaceColor = P.dirShades{3}(3,:); end

ax = gca;
ax.FontSize = 10;        % affects y‑axis, title, etc.
ax.XAxis.FontSize = 10;  % explicitly fixes categorical x‑tick labels

end



function [h0, h45, h90] = subplotBarsGroupedOld(plot_idx, total_idx, t1_in, tens_in)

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

ax = gca;
ax.FontSize = 10;        % affects y‑axis, title, etc.
ax.XAxis.FontSize = 10;  % explicitly fixes categorical x‑tick labels

xlabel('Wave direction', 'fontsize', 11, 'fontname', 'Arial');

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

function addCurrentOnlyMarkers(h0, h45, h90, t_0mbsl, t_5mbsl, t_10mbsl, t_0mbsl_0, t_5mbsl_0, t_10mbsl_0)
    t_submergence = {t_0mbsl, t_5mbsl, t_10mbsl};
    t_zeros = {t_0mbsl_0, t_5mbsl_0, t_10mbsl_0};
    bar_groups = {h0, h45, h90};
    current_dirs = [0, 45, 90];

    for bg_idx = 1:length(bar_groups)
        h_bars = bar_groups{bg_idx};
        curr_dir = current_dirs(bg_idx);

        for subm_idx = 1:length(t_submergence)
            t_test = t_submergence{subm_idx};
            t_zero = t_zeros{subm_idx};

            if isempty(t_test.test_ID) || isempty(t_zero.test_ID) || subm_idx > length(h_bars)
                continue;
            end

            % Find tests with matching current direction at this submergence level
            idx_curr = t_test.currentDirection == curr_dir;
            test_indices = find(idx_curr);

            if isempty(test_indices)
                continue;
            end

            % For each test case at this submergence/current direction, check for matching current-only case
            for test_pos = 1:length(test_indices)
                test_idx = test_indices(test_pos);
                current_speed = t_test.currentSpeed(test_idx);
                backbone_depth = t_test.backboneDepth(test_idx);

                % Find matching current-only case with same speed, direction, and submergence
                match_idx = find(t_zero.currentSpeed == current_speed & ...
                                 t_zero.currentDirection == curr_dir & ...
                                 t_zero.backboneDepth == backbone_depth);

                if ~isempty(match_idx)
                    bar_obj = h_bars(subm_idx);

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

% figure;
% set(gcf,'position',[200 200 600 690])
% 
% legendStr = {'50m depth ', '35m depth     0° currents →', '25m depth  ', '', ...
%              '50m depth ', '35m depth     45° currents ↙', '25m depth  ', '', ...
%              '50m depth ', '35m depth     90° currents ↓', '25m depth  '};  % 11 entries
% 
% [h01, h451, h901] = subplotBars(1, 2, t1Surface25_3, tens1Surface_3);
% ax1 = gca;
% title({'Max warp tension in single backbone (surface)', '50 cm/s currents and 3m 7.5s waves',''}, 'fontsize', 11)
% set(ax1,'position', [0.0850 0.6174 0.5683 0.3058])
% ax1.XAxis.FontSize = 10;
% ylabel('Max. warp tension (te-f)', 'fontsize', 11);
% %ylim([0 1])
% sep = plot(nan, nan, 'w', 'Visible', 'off');   % guaranteed-valid separator
% 
% legendHandles = [ ...
%     h01(1) h01(2) h01(3) sep ...
%     h451(1) h451(2) h451(3) sep ...
%     h901(1) h901(2) h901(3) ...
% ];
% 
% lgd1 = legend(legendHandles, legendStr,'box','off','position', [0.6648 0.6157 0.3350 0.2362]);
% grid on
% 
% [h02, h452, h902] = subplotBars(2, 2, t2Surface25_3, tens2Surface_3);
% ax2 = gca;
% title({'Max warp tension in double backbone (surface)', 'in 50 cm/s currents and 3m 7.5s waves',''}, 'fontsize', 11)
% ax2.YAxisLocation = 'right';
% set(ax2,'position', [0.3550 0.1000 0.5683 0.3058])
% ylabel('Max. warp tension (te-f)', 'fontsize', 11);
% 
% legendHandles = [ ...
%     h02(1) h02(2) h02(3) sep ...
%     h452(1) h452(2) h452(3) sep ...
%     h902(1) h902(2) h902(3) ...
% ];
% 
% lgd2 = legend(legendHandles, legendStr,'box','off', 'position', [0.0031 0.1000 0.3353 0.2403]);
% 
% grid on
% 


%%%%%%%%%%%%%%%%
