function saveFigures(names)
%SAVEFIGURES  Add panel letters and save the open figures, in the order they were created, to
%   plotting/part1/output/<name>.png and .tif (600 dpi), vector .eps and .fig.
%   names: one file name, or a cell array with one name per figure.
names = cellstr(names);
outDir = fullfile(fileparts(mfilename('fullpath')), 'output');
if ~exist(outDir, 'dir'), mkdir(outDir); end
figs = flip(findall(0, 'type', 'figure'));
assert(numel(figs) == numel(names), 'saveFigures: %d figures open, %d names given', numel(figs), numel(names));
for k = 1:numel(figs)
    addPanelLabels(figs(k));
    keepExportMargins(figs(k));
    f = fullfile(outDir, names{k});
    exportgraphics(figs(k), [f '.png'], 'Resolution', 600);
    exportgraphics(figs(k), [f '.tif'], 'Resolution', 600);
    exportgraphics(figs(k), [f '.eps'], 'ContentType', 'vector');
    savefig(figs(k), [f '.fig']);
end
end
