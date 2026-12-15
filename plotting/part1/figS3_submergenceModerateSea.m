clear; close all;
% Fig S3: maximum warp tension of Gen-Sbs at the surface and submerged 5 m and 10 m,
% 50 m water depth, 3 m / 7.5 s waves, 50 cm/s current (format of Fig 10).

resultsDir = fullfile(fileparts(fileparts(fileparts(mfilename('fullpath')))), 'results');
main = readtable(fullfile(resultsDir, 'tension_gensbs.csv'), 'TextType', 'string');
sens = readtable(fullfile(resultsDir, 'sensitivity', 'tension_gensbs.csv'), 'TextType', 'string');
cols = {'submergence', 'currentSpeed', 'currentDirection', 'waveHeight', 'waveDirection', 'maxTension'};
t = [main(main.waterDepth == 50, cols); sens(sens.series == "moderateSea", cols)];
t.maxTension = t.maxTension / 1000;
t = t(t.currentSpeed > 0, :);

levels = ["surface", "5mbsl", "10mbsl"];
dirs = [0 45 90];
P = okabeItoPalette();

fig = figure('Position', [40 40 600 440]);
ax = axes(fig, 'Position', [0.0767 0.13 0.6150 0.76]);
hold(ax, 'on');
yMax = 10;
h = cell(1, 3);
for c = 1:3
    Y = nan(3, 3);
    for w = 1:3
        for s = 1:3
            k = t.waveHeight == 3 & t.currentDirection == dirs(c) & t.waveDirection == dirs(w) & t.submergence == levels(s);
            Y(w, s) = t.maxTension(k);
        end
    end
    h{c} = bar(ax, (c - 1) * 3 + (1:3), Y, 'grouped', 'BarWidth', 0.9);
    for s = 1:3
        h{c}(s).FaceColor = P.dirShades{c}(s, :);
        for w = 1:3
            k = t.waveHeight == 0 & t.currentDirection == dirs(c) & t.submergence == levels(s);
            drawCurrentOnlyLine(h{c}(s).XEndPoints(w), 0.1, t.maxTension(k));
        end
    end
    fprintf('Current %d deg: surface / 5 / 10 mbsl (te-f)\n', dirs(c));
    disp(round(Y, 2));
end

ylim(ax, [0 yMax]);
xlim(ax, [0.5 9.5]);
ax.XTick = 1:9;
ax.XTickLabel = repmat({'0°', '45°', '90°'}, 1, 3);
ax.FontSize = 10;
ax.FontName = 'Arial';
grid(ax, 'on');
ax.XGrid = 'off';
xlabel(ax, 'Wave direction', 'FontSize', 11);
ylabel(ax, 'Max. warp tension (te-f)', 'FontSize', 11);
title(ax, 'Max. warp tension of Gen-Sbs under 3 m / 7.5 s waves', ...
      'FontSize', 11, 'FontWeight', 'normal');
ax.Title.Units = 'normalized';
ax.Title.Position(2) = 1.03;
addCurrentGroupLabels(ax, yMax - 0.35, 3);
for c = 1:3
    labelBarBases(ax, h{c}, {'0', '5', '10'}, 6.5);
end

blank = @() plot(ax, nan, nan, 'w');
str = {'Water depth: 50 m', 'Current spd: 50 cm·s^{-1}', 'Wave height: 3 m', 'Wave period: 7.5 s', ''};
hl = [blank() blank() blank() blank() blank()];
for c = 1:3
    hl = [hl blank() h{c}(1) h{c}(2) h{c}(3) blank()]; %#ok<AGROW>
    str = [str sprintf('Current direction: %d°', dirs(c)), ...
           {' Surface (0)', ' Submerged 5 m', ' Submerged 10 m', ''}]; %#ok<AGROW>
end
hl = [hl plot(ax, nan, nan, 'k-', 'LineWidth', 2.4)];
str = [str {'Currents-only tension'}];
lgd = legend(ax, hl, str, 'Box', 'off', 'FontSize', 9, 'FontName', 'Arial', ...
             'Position', [0.6950 0.08 0.2900 0.80]);
lgd.ItemTokenSize = [12 12];

saveFigures('figS3');
