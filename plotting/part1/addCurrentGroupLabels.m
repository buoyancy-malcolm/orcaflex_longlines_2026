function addCurrentGroupLabels(ax, yText, nPerGroup)
%ADDCURRENTGROUPLABELS  Dashed separators and 'Current dir.' labels over the three
%   current-direction groups.
xline(ax, nPerGroup + 0.5, '--', 'Color', [0.5 0.5 0.5], 'LineWidth', 1, 'HandleVisibility', 'off');
xline(ax, 2 * nPerGroup + 0.5, '--', 'Color', [0.5 0.5 0.5], 'LineWidth', 1, 'HandleVisibility', 'off');
dirs = [0 45 90];
for g = 1:3
    text(ax, (g - 1) * nPerGroup + (nPerGroup + 1) / 2, yText, sprintf('Current dir.: %d°', dirs(g)), ...
         'HorizontalAlignment', 'center', 'FontSize', 10, 'FontName', 'Arial', 'HandleVisibility', 'off');
end
end
