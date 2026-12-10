clear; close all;
% Fig 11: maximum warp tension of the four designs submerged 5 m and 10 m,
% 50 m water depth, 7 m waves, 50 cm/s current.

files   = {'gensbs', 'gendbs', 'offsbs', 'offdbs'};
designs = {'Gen-Sbs', 'Gen-Dbs', 'Off-Sbs', 'Off-Dbs'};
codes   = 1:4;

T = cell(1,4);
for k = 1:4
    T{k} = loadResults('tension', files{k});
    T{k} = convert2tonnes(T{k});
    T{k} = applyDesign(T{k}, designs{k}, codes(k));
end

% ========== 5 mbsl ==========
conds5 = {
    "currentSpeed > 0"
    "waterDepth == 50"
    "waveHeight == 7"
    "backboneDepth == -5"
    };

% Filter each design
t5_single = filterFields(T{1}, conds5);
t5_double = filterFields(T{2}, conds5);
t5_offsbs = filterFields(T{3}, conds5);
t5_offdbs = filterFields(T{4}, conds5);

% Filter wave directions to only 0, 45, 90
idx_wave = t5_single.waveDirection == 0 | t5_single.waveDirection == 45 | t5_single.waveDirection == 90;
t5_single = filterByIndex(t5_single, idx_wave);
idx_wave = t5_double.waveDirection == 0 | t5_double.waveDirection == 45 | t5_double.waveDirection == 90;
t5_double = filterByIndex(t5_double, idx_wave);
idx_wave = t5_offsbs.waveDirection == 0 | t5_offsbs.waveDirection == 45 | t5_offsbs.waveDirection == 90;
t5_offsbs = filterByIndex(t5_offsbs, idx_wave);
idx_wave = t5_offdbs.waveDirection == 0 | t5_offdbs.waveDirection == 45 | t5_offdbs.waveDirection == 90;
t5_offdbs = filterByIndex(t5_offdbs, idx_wave);

% Sort by current and wave direction
t5_single = sortByCurrentAndWave(t5_single);
t5_double = sortByCurrentAndWave(t5_double);
t5_offsbs = sortByCurrentAndWave(t5_offsbs);
t5_offdbs = sortByCurrentAndWave(t5_offdbs);

% Load current-only data (no waves) for 5 mbsl
conds5_0 = {
    "currentSpeed > 0"
    "waterDepth == 50"
    "waveHeight == 0"
    "backboneDepth == -5"
    };
t5_single_0 = filterFields(T{1}, conds5_0);
t5_double_0 = filterFields(T{2}, conds5_0);
t5_offsbs_0 = filterFields(T{3}, conds5_0);
t5_offdbs_0 = filterFields(T{4}, conds5_0);
t5_single_0 = sortByCurrentAndWave(t5_single_0);
t5_double_0 = sortByCurrentAndWave(t5_double_0);
t5_offsbs_0 = sortByCurrentAndWave(t5_offsbs_0);
t5_offdbs_0 = sortByCurrentAndWave(t5_offdbs_0);

% Concatenate tensions into matrix (4 designs x n tests)
tens5 = cat(1, t5_single.maxTension, t5_double.maxTension, t5_offsbs.maxTension, t5_offdbs.maxTension);
tens5 = tens5.';  % Transpose to (n tests x 4 designs)

% Debug: Check lengths and current direction breakdown
disp('5 mbsl dataset lengths:')
disp(['t5_single: ' num2str(length(t5_single.test_ID))])
disp(['  0°: ' num2str(sum(t5_single.currentDirection == 0)) ', 45°: ' num2str(sum(t5_single.currentDirection == 45)) ', 90°: ' num2str(sum(t5_single.currentDirection == 90))])

% ========== 10 mbsl ==========
conds10 = {
    "currentSpeed > 0"
    "waterDepth == 50"
    "waveHeight == 7"
    "backboneDepth == -10"
    };

% Filter each design
t10_single = filterFields(T{1}, conds10);
t10_double = filterFields(T{2}, conds10);
t10_offsbs = filterFields(T{3}, conds10);
t10_offdbs = filterFields(T{4}, conds10);

% Filter wave directions to only 0, 45, 90
idx_wave = t10_single.waveDirection == 0 | t10_single.waveDirection == 45 | t10_single.waveDirection == 90;
t10_single = filterByIndex(t10_single, idx_wave);
idx_wave = t10_double.waveDirection == 0 | t10_double.waveDirection == 45 | t10_double.waveDirection == 90;
t10_double = filterByIndex(t10_double, idx_wave);
idx_wave = t10_offsbs.waveDirection == 0 | t10_offsbs.waveDirection == 45 | t10_offsbs.waveDirection == 90;
t10_offsbs = filterByIndex(t10_offsbs, idx_wave);
idx_wave = t10_offdbs.waveDirection == 0 | t10_offdbs.waveDirection == 45 | t10_offdbs.waveDirection == 90;
t10_offdbs = filterByIndex(t10_offdbs, idx_wave);

% Sort by current and wave direction
t10_single = sortByCurrentAndWave(t10_single);
t10_double = sortByCurrentAndWave(t10_double);
t10_offsbs = sortByCurrentAndWave(t10_offsbs);
t10_offdbs = sortByCurrentAndWave(t10_offdbs);

% Load current-only data (no waves) for 10 mbsl
conds10_0 = {
    "currentSpeed > 0"
    "waterDepth == 50"
    "waveHeight == 0"
    "backboneDepth == -10"
    };
t10_single_0 = filterFields(T{1}, conds10_0);
t10_double_0 = filterFields(T{2}, conds10_0);
t10_offsbs_0 = filterFields(T{3}, conds10_0);
t10_offdbs_0 = filterFields(T{4}, conds10_0);
t10_single_0 = sortByCurrentAndWave(t10_single_0);
t10_double_0 = sortByCurrentAndWave(t10_double_0);
t10_offsbs_0 = sortByCurrentAndWave(t10_offsbs_0);
t10_offdbs_0 = sortByCurrentAndWave(t10_offdbs_0);

% Concatenate tensions into matrix (4 designs x n tests)
tens10 = cat(1, t10_single.maxTension, t10_double.maxTension, t10_offsbs.maxTension, t10_offdbs.maxTension);
tens10 = tens10.';  % Transpose to (n tests x 4 designs)

% Debug: Check lengths and current direction breakdown
disp('10 mbsl dataset lengths:')
disp(['t10_single: ' num2str(length(t10_single.test_ID))])
disp(['  0°: ' num2str(sum(t10_single.currentDirection == 0)) ', 45°: ' num2str(sum(t10_single.currentDirection == 45)) ', 90°: ' num2str(sum(t10_single.currentDirection == 90))])

figure;
set(gcf,'position',[40 40 605 790])

% Top subplot: 5 mbsl
[h01, h451, h901] = subplotBarsGroupedOld(1, 2, t5_single, t5_double, t5_offsbs, t5_offdbs, tens5, t5_single_0, t5_double_0, t5_offsbs_0, t5_offdbs_0);
axSub1 = gca;

titleSub = title('Max. warp tensions of four farming systems at two submergence depths', 'fontsize', 11, 'fontweight', 'normal', 'fontname', 'Arial');
axSub1.Title.Position = [6.8291   14.4853    0.0000];
axSub1.TitleFontSizeMultiplier = 1.0;
axSub1.XAxis.FontSize = 10;
set(axSub1, 'fontname', 'Arial');
ylabel('Max. warp tension (te-f)', 'fontsize', 11, 'fontname', 'Arial');
ylim([0 14])

sep = plot(nan, nan, 'w', 'Visible', 'off');   % guaranteed-valid separator
headerLineCurrentSpd1 = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);  % dummy for header
headerLineWaveHeight1 = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);  % dummy for header
headerLineWavePeriod1 = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);  % dummy for header
headerLineFarmSystem1= plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);  % dummy for header
headerLineSubmergeDepth1= plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);  % dummy for header
% Add a dummy line for the current-only legend entry
currentOnlyLine = plot(nan, nan, 'k-', 'LineWidth', 2.4);
legendHandles1 = [ ...
    headerLineSubmergeDepth1, sep, headerLineCurrentSpd1, headerLineWaveHeight1, headerLineWavePeriod1,sep,  ...
    h01(1), h01(2), h01(3), h01(4), sep ...
    currentOnlyLine
];
legendStrSingle1 = {'\bfSubmerged 5 m', '','Current spd: 50 cm·s^{-1}', 'Wave height: 7 m', 'Wave period: 12 s', '',  ...
             '  Gen-Sbs (GS)', ...
             '  Gen-Dbs (GD)', ...
             '  Off-Sbs (OS)', ...
             '  Off-Dbs (OD)', '', ...
             'Currents-only tension'};
lgd1Single = legend(axSub1, legendHandles1, legendStrSingle1,'box','off','position', [0.6983 0.6247 0.2948 0.2528], 'fontsize', 10, 'fontname', 'Arial','AutoUpdate','off');
lgd1Single.ItemTokenSize = [12 12];

grid on


% Add vertical dashed lines between current direction groups
n_wave_dirs_0 = sum(t5_single.currentDirection == 0);
n_wave_dirs_45 = sum(t5_single.currentDirection == 45);
n_wave_dirs_90 = sum(t5_single.currentDirection == 90);
xline(n_wave_dirs_0 + 0.5, '--', 'Color', [0.5 0.5 0.5], 'LineWidth', 1)
xline(n_wave_dirs_0 + n_wave_dirs_45 + 0.5, '--', 'Color', [0.5 0.5 0.5], 'LineWidth', 1)

% Add current direction labels
center_x1 = (n_wave_dirs_0 + 1) / 2;
center_x2 = (2*n_wave_dirs_0 + n_wave_dirs_45 + 1) / 2;
center_x3 = (2*n_wave_dirs_0 + 2*n_wave_dirs_45 + n_wave_dirs_90 + 1) / 2;
text(center_x1, 13, 'Current dir.: 0°', 'HorizontalAlignment', 'center', 'fontsize', 10, 'fontname', 'Arial');
text(center_x2, 13, 'Current dir.: 45°', 'HorizontalAlignment', 'center', 'fontsize', 10, 'fontname', 'Arial');
text(center_x3, 13, 'Current dir.: 90°', 'HorizontalAlignment', 'center', 'fontsize', 10, 'fontname', 'Arial');

disp(['5 mbsl XLim: ' char(axSub1.XLim(1)) ' to ' char(axSub1.XLim(2))])

% Bottom subplot: 10 mbsl
[h02, h452, h902] = subplotBarsGroupedOld(2, 2, t10_single, t10_double, t10_offsbs, t10_offdbs, tens10, t10_single_0, t10_double_0, t10_offsbs_0, t10_offdbs_0);
axSub2 = gca;
set(axSub2, 'fontname', 'Arial');
ylabel('Max. warp tension (te-f)', 'fontsize', 11, 'fontname', 'Arial');
ylim([0 14])
grid on

% Add dummy line for current-only legend entry
currentOnlyLine2 = plot(nan, nan, 'k-', 'LineWidth', 2.4);

% Add vertical dashed lines between current direction groups
n_wave_dirs_0 = sum(t10_single.currentDirection == 0);
n_wave_dirs_45 = sum(t10_single.currentDirection == 45);
n_wave_dirs_90 = sum(t10_single.currentDirection == 90);
xline(n_wave_dirs_0 + 0.5, '--', 'Color', [0.5 0.5 0.5], 'LineWidth', 1)
xline(n_wave_dirs_0 + n_wave_dirs_45 + 0.5, '--', 'Color', [0.5 0.5 0.5], 'LineWidth', 1)

% Add current direction labels
center_x1 = (n_wave_dirs_0 + 1) / 2;
center_x2 = (2*n_wave_dirs_0 + n_wave_dirs_45 + 1) / 2;
center_x3 = (2*n_wave_dirs_0 + 2*n_wave_dirs_45 + n_wave_dirs_90 + 1) / 2;
text(center_x1, 13, 'Current dir.: 0°', 'HorizontalAlignment', 'center', 'fontsize', 10, 'fontname', 'Arial');
text(center_x2, 13, 'Current dir.: 45°', 'HorizontalAlignment', 'center', 'fontsize', 10, 'fontname', 'Arial');
text(center_x3, 13, 'Current dir.: 90°', 'HorizontalAlignment', 'center', 'fontsize', 10, 'fontname', 'Arial');

% Create single legend at bottom
sep = plot(nan, nan, 'w', 'Visible', 'off');   % guaranteed-valid separator
headerLineCurrentSpd2 = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);  % dummy for header
headerLineWaveHeight2 = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);  % dummy for header
headerLineWavePeriod2 = plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);  % dummy for header
headerLineFarmSystem2= plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);  % dummy for header
headerLineSubmergeDepth2= plot(nan, nan, 'Color', 'w', 'LineWidth', 0.01);  % dummy for header
% Add a dummy line for the current-only legend entry
currentOnlyLine = plot(nan, nan, 'k-', 'LineWidth', 2.4);
legendHandles2 = [ ...
    headerLineSubmergeDepth2, sep, headerLineCurrentSpd2, headerLineWaveHeight2, headerLineWavePeriod2,sep,  ...
    h02(1), h02(2), h02(3), h02(4), sep ...
    currentOnlyLine
];
legendStrSingle2 = {'\bfSubmerged 10 m', '','Current spd: 50 cm·s^{-1}', 'Wave height: 7 m', 'Wave period: 12 s', '', ...
            '  Gen-Sbs (GS)', ...
             '  Gen-Dbs (GD)', ...
             '  Off-Sbs (OS)', ...
             '  Off-Dbs (OD)', '', ...
             'Currents-only tension'};
lgd2Single = legend(axSub2, legendHandles2, legendStrSingle2,'box','off','position', [0.7033 0.1273 0.2948 0.2528], 'fontsize', 10, 'fontname', 'Arial','AutoUpdate','off');
lgd2Single.ItemTokenSize = [12 12];
grid on

set(axSub1,'Position', [0.0767 0.5505 0.6450 0.4075])
set(axSub2,'Position', [0.0767    0.0735    0.6450 0.4075])
set(lgd1Single, 'Position', [0.7300 0.6422 0.2592 0.2453])
set(lgd2Single, 'Position', [0.7300 0.1523 0.2592 0.2453])
designLabels = {'GS', 'GD', 'OS', 'OD'};   % abbreviations, defined in the legend
for hh = {h01, h451, h901}, labelBarBases(axSub1, hh{1}, designLabels, 6.5); end
for hh = {h02, h452, h902}, labelBarBases(axSub2, hh{1}, designLabels, 6.5); end
axSub1.Title.Units = 'normalized';
axSub1.Title.Position(1) = (0.5 - axSub1.Position(1)) / axSub1.Position(3);
axSub1.Title.Position(2) = 1.02;
set(axSub1, 'XGrid', 'off', 'YGrid', 'on', 'XMinorGrid', 'off', 'YMinorGrid', 'off')
set(axSub2, 'XGrid', 'off', 'YGrid', 'on', 'XMinorGrid', 'off', 'YMinorGrid', 'off')

saveFigures('fig11');


function [h0, h45, h90] = subplotBarsGroupedOld(plot_idx, total_idx, t_single, t_double, t_offsbs, t_offdbs, tens_in, t_single_0, t_double_0, t_offsbs_0, t_offdbs_0)

t1_in = t_single;  % for label generation
sz = size(tens_in);

for ff = 1:length(t1_in.test_ID)
    xAxisStr{ff}  = sprintf('%g° currents, %g° waves', t1_in.currentDirection(ff), t1_in.waveDirection(ff));
    xAxisLabel{ff} = sprintf('%g°', t1_in.waveDirection(ff));
end

idx0  = t1_in.currentDirection == 0;
idx45 = t1_in.currentDirection == 45;
idx90 = t1_in.currentDirection == 90;

subplot(total_idx, 1, plot_idx)
cla reset  % Clear axis completely and reset to defaults
hold on

% 0° currents - create categorical with only filtered data
cat0 = categorical(xAxisStr(idx0));
cat0 = removecats(cat0);  % Remove any unused categories
h0 = bar(cat0, tens_in(idx0, :), 'grouped', 'BarWidth', 0.9);
P = okabeItoPalette();
h0(1).FaceColor = P.design(1,:);
h0(1).FontSize = 10;
if sz(2) > 1, h0(2).FaceColor = P.design(2,:); end
if sz(2) > 2, h0(3).FaceColor = P.design(3,:); end
if sz(2) > 3, h0(4).FaceColor = P.design(4,:); end
set(gca,'XTickLabel', xAxisLabel(idx0))
set(gca,'fontsize',10)

% 45° currents
cat45 = categorical(xAxisStr(idx45));
cat45 = removecats(cat45);  % Remove any unused categories
h45 = bar(cat45, tens_in(idx45, :), 'grouped', 'BarWidth', 0.9);
h45(1).FaceColor = P.design(1,:);
if sz(2) > 1, h45(2).FaceColor = P.design(2,:); end
if sz(2) > 2, h45(3).FaceColor = P.design(3,:); end
if sz(2) > 3, h45(4).FaceColor = P.design(4,:); end

% 90° currents
cat90 = categorical(xAxisStr(idx90));
cat90 = removecats(cat90);  % Remove any unused categories
h90 = bar(cat90, tens_in(idx90, :), 'grouped', 'BarWidth', 0.9);
h90(1).FaceColor = P.design(1,:);
if sz(2) > 1, h90(2).FaceColor = P.design(2,:); end
if sz(2) > 2, h90(3).FaceColor = P.design(3,:); end
if sz(2) > 3, h90(4).FaceColor = P.design(4,:); end

% Add markers for current-only cases
addCurrentOnlyMarkers(h0, h45, h90, t_single, t_double, t_offsbs, t_offdbs, t_single_0, t_double_0, t_offsbs_0, t_offdbs_0);

xlabel('Wave direction', 'fontsize', 11, 'fontname', 'Arial');

ax = gca;
ax.FontSize = 10;
ax.XAxis.FontSize = 10;
set(ax, 'fontname', 'Arial');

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


function addCurrentOnlyMarkers(h0, h45, h90, t_single, t_double, t_offsbs, t_offdbs, t_single_0, t_double_0, t_offsbs_0, t_offdbs_0)
    t_list = {t_single, t_double, t_offsbs, t_offdbs};
    t_list_0 = {t_single_0, t_double_0, t_offsbs_0, t_offdbs_0};
    bar_groups = {h0, h45, h90};
    current_dirs = [0, 45, 90];

    for bg_idx = 1:length(bar_groups)
        h_bars = bar_groups{bg_idx};
        curr_dir = current_dirs(bg_idx);

        for design_idx = 1:length(t_list)
            t_test = t_list{design_idx};
            t_zero = t_list_0{design_idx};

            if isempty(t_test.test_ID) || isempty(t_zero.test_ID) || design_idx > length(h_bars)
                continue;
            end

            % Find tests with matching current direction
            idx_curr = t_test.currentDirection == curr_dir;
            test_indices = find(idx_curr);

            if isempty(test_indices)
                continue;
            end

            % For each test case, check for matching current-only case
            for test_pos = 1:length(test_indices)
                test_idx = test_indices(test_pos);
                current_speed = t_test.currentSpeed(test_idx);

                % Find matching current-only case with same speed and direction
                match_idx = find(t_zero.currentSpeed == current_speed & ...
                                 t_zero.currentDirection == curr_dir);

                if ~isempty(match_idx)
                    bar_obj = h_bars(design_idx);

                    % Plot the current-only tension value as a horizontal line
                    if ~isempty(bar_obj.XEndPoints) && test_pos <= length(bar_obj.XEndPoints)
                        x_pos = bar_obj.XEndPoints(test_pos);
                        current_only_tension = t_zero.maxTension(match_idx(1));
                        bar_width = 0.45 * abs(h_bars(min(2, numel(h_bars))).XEndPoints(1) - h_bars(1).XEndPoints(1));
                        if bar_width == 0, bar_width = 0.1; end

                        if ~isnan(current_only_tension) && current_only_tension > 0
                            drawCurrentOnlyLine(x_pos, bar_width, current_only_tension);
                        end
                    end
                end
            end
        end
    end
end


function t_out = applyDesign(t_in, designString, designCode)
t_out = t_in;
t_out.design = cell(1, length(t_out.test_ID));
for dd = 1:length(t_out.design)
    t_out.design{dd}    = designString;
    t_out.designCode(dd) = designCode;
end
end
