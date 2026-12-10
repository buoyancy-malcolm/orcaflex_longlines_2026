function drawCurrentOnlyLine(x, halfWidth, y)
%DRAWCURRENTONLYLINE  Currents-only reference drawn across a bar:
%   a thick black line on a slightly wider white outline, so it stays visible on
%   dark and light bars alike and in greyscale.
plot([x - halfWidth, x + halfWidth], [y y], '-', 'Color', 'w', 'LineWidth', 4.2, ...
     'HandleVisibility', 'off');
plot([x - halfWidth, x + halfWidth], [y y], 'k-', 'LineWidth', 2.4, 'HandleVisibility', 'off');
end
