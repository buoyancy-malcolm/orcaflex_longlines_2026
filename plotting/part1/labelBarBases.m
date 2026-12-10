function labelBarBases(ax, hBars, labels, fontSize)
%LABELBARBASES  Direct label inside the foot of every bar, so the series
%   (depth, submergence or design) can be read without relying on colour shade.
%   hBars: bar series; labels: one char/string per series. Call after ylim is set.
yl = ylim(ax);
y0 = yl(1) + 0.012 * diff(yl);
for k = 1:numel(hBars)
    b = hBars(k);
    c = b.FaceColor;
    lum = 0.2126 * c(1) + 0.7152 * c(2) + 0.0722 * c(3);
    if lum < 0.45, tc = 'w'; else, tc = 'k'; end
    xs = b.XEndPoints;
    ys = b.YEndPoints;
    for j = 1:numel(xs)
        if isfinite(ys(j)) && ys(j) > 0
            text(ax, xs(j), y0, char(labels{k}), 'Rotation', 90, 'Color', tc, ...
                 'FontSize', fontSize, 'FontName', 'Arial', 'FontWeight', 'normal', ...
                 'HorizontalAlignment', 'left', 'VerticalAlignment', 'middle', ...
                 'HandleVisibility', 'off');
        end
    end
end
end
