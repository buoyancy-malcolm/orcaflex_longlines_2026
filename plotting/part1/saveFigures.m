function saveFigures(stem)
%SAVEFIGURES  Save every open figure to plotting/part1/output/<stem>_<n>.png (300 dpi) and .fig.
outDir = fullfile(fileparts(mfilename('fullpath')), 'output');
if ~exist(outDir, 'dir'), mkdir(outDir); end
figs = flip(findall(0, 'type', 'figure'));
for k = 1:numel(figs)
    keepExportMargins(figs(k));
    f = fullfile(outDir, sprintf('%s_%d', stem, k));
    exportgraphics(figs(k), [f '.png'], 'Resolution', 300);
    savefig(figs(k), [f '.fig']);
end
end
