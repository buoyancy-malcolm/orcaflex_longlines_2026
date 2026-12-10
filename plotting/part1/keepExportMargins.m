function keepExportMargins(fig)
%KEEPEXPORTMARGINS  Two 1-pixel near-white (RGB 252) marks in opposite corners of the figure.
%   Keeps exportgraphics from cropping the outer labels and legend.
c = [0.99 0.99 0.99];
annotation(fig, 'line', [0.001 0.004], [0.002 0.002], 'Color', c);
annotation(fig, 'line', [0.996 0.999], [0.998 0.998], 'Color', c);
end
