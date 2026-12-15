function addPanelLabels(fig)
%ADDPANELLABELS  Bold A, B, ... at the top left of each panel, ordered top to bottom.
ax = findall(fig, 'type', 'axes');
if numel(ax) < 2, return; end
pos = vertcat(ax.Position);
[~, order] = sort(pos(:, 2) + pos(:, 4), 'descend');
for k = 1:numel(order)
    a = ax(order(k));
    p = a.Position;
    y = p(2) + p(4) + 0.012;
    if ~isempty(a.Title.String)
        a.Title.Units = 'normalized';
        e = a.Title.Extent;
        y = p(2) + (e(2) + e(4) / 2) * p(4);
    end
    annotation(fig, 'textbox', [0.005 y - 0.02 0.04 0.04], 'String', char('A' + k - 1), ...
               'EdgeColor', 'none', 'FontName', 'Arial', 'FontSize', 13, 'FontWeight', 'bold', ...
               'HorizontalAlignment', 'left', 'VerticalAlignment', 'middle', 'Margin', 0);
end
end
