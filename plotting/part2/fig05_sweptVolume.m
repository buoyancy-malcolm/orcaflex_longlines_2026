% Part 2 Figure 5: construction of the swept volume and envelopes at three
% wave directions. Merges the former Figures 5 and 6 into one 2x2 figure.
% Gen-Sbs, 7 m / 12 s waves, no current.
clear; close all;
% Point clouds and alpha shapes (alpha = 0.1, 0-300 s after build-up) of runs gensbs_025, _026 and _027,
% kept in data/fig05_sweptVolume under the runs' original batch names (see the README there).
dataDir = fullfile(fileparts(mfilename('fullpath')), '..', '..', 'data', 'fig05_sweptVolume');
outDir  = fullfile(fileparts(mfilename('fullpath')), 'output');
runs = {'singleReRun_73_surface_0.0cms0.0deg_7.0m12.0s_0.0deg', ...
        'singleReRun_74_surface_0.0cms0.0deg_7.0m12.0s_45.0deg', ...
        'singleReRun_75_surface_0.0cms0.0deg_7.0m12.0s_90.0deg'};
d = cell(1,3);
for k = 1:3
    d{k} = load(fullfile(dataDir, [runs{k} '.sim_alpha_shape.mat']));
end

blue   = [0.3 0.5 0.9];
step   = 5;                     % plot every fifth sampled point
xlims  = [100 380]; ylims = [-5 55]; zlims = [-8 5];   % fits all three runs (y reaches 52.9 m at 90 deg)
viewBD = [-74.6 4.6];
fs = 8; font = 'Arial';

fig = figure('Units','centimeters','Position',[2 2 18 11],'Color','w');
t = tiledlayout(fig,2,2,'TileSpacing','compact','Padding','compact');

% A: point cloud and static backbone (90 deg run)
ax = nexttile(t,1); f = d{3}; P = f.all_points(1:step:end,:);
plot3(ax, f.initial_position(:,2), f.initial_position(:,3), f.initial_position(:,4), 'k', 'LineWidth', 2.5); hold(ax,'on')
scatter3(ax, P(:,1), P(:,2), P(:,3), 3, 'filled', 'MarkerFaceColor', blue, 'MarkerEdgeColor','none', 'MarkerFaceAlpha', 0.5)
pbaspect(ax,[4 1 1]); grid(ax,'on')
style(ax, 'A', 'Point cloud of backbone nodes during simulation', fs, font)

% B-D: envelopes at 0, 45 and 90 deg
ttl = {'0° wave direction (planar: no swept volume)', '45° wave direction', '90° wave direction'};
for k = 1:3
    ax = nexttile(t,k+1); f = d{k}; P = f.all_points(1:step:end,:);
    scatter3(ax, P(:,1), P(:,2), P(:,3), 3, 'filled', 'MarkerFaceColor', blue, 'MarkerEdgeColor','none', 'MarkerFaceAlpha', 0.15); hold(ax,'on')
    if k > 1
        trisurf(f.faces+1, f.vertices(:,1), f.vertices(:,2), f.vertices(:,3), 'Parent', ax, ...
                'FaceColor', [0.3 0.5 0.8], 'FaceAlpha', 0.25, 'EdgeColor', 'none')
    end
    pbaspect(ax,[4 1 0.4]); xlim(ax,xlims); ylim(ax,ylims); zlim(ax,zlims); view(ax,viewBD); grid(ax,'on')
    style(ax, char('A'+k), ttl{k}, fs, font)
end

% panel headings at one height per row, aligned to the top of the taller tile
drawnow
axs = flip(findobj(t.Children, 'Type', 'axes'));
for r = 0:1
    row = axs(2*r + (1:2));
    top = max(arrayfun(@(a) a.OuterPosition(2) + a.OuterPosition(4), row));
    for a = row(:)'
        annotation(fig, 'textbox', [a.OuterPosition(1) top - 0.06 a.OuterPosition(3) 0.06], 'String', a.UserData, ...
            'EdgeColor', 'none', 'HorizontalAlignment', 'center', 'VerticalAlignment', 'top', 'FontName', font, 'FontSize', fs)
    end
end

exportgraphics(fig, fullfile(outDir,'fig05_sweptVolume.tif'), 'Resolution', 600)
exportgraphics(fig, fullfile(outDir,'fig05_sweptVolume.pdf'), 'ContentType','vector')
exportgraphics(fig, fullfile(outDir,'fig05_sweptVolume.eps'), 'ContentType','vector')

function style(ax, letter, ttl, fs, font)
    title(ax, ' ', 'FontSize', fs, 'FontName', font)
    ax.UserData = ['\fontsize{' num2str(fs+2) '}\bf' letter '\rm\fontsize{' num2str(fs) '}   ' ttl];
    xlabel(ax,'X'); ylabel(ax,'Y')
    zlabel(ax,'Z    ','Rotation',0,'HorizontalAlignment','right','VerticalAlignment','middle')
    set(ax, 'XTickLabel','', 'YTickLabel','', 'ZTickLabel','', 'FontSize', fs, 'FontName', font)
end
