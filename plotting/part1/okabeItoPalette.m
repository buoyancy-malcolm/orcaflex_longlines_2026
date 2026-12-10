function P = okabeItoPalette()
%OKABEITOPALETTE  Colour-blind-safe palette used by the Part 1 figures.
%   Okabe & Ito (2008): blue #0072B2, orange #E69F00, bluish green #009E73, vermillion #D55E00.
%   P.dir(k,:)      base colour for current/wave direction 0, 45, 90 deg (k = 1..3)
%   P.dirShades{k}  3x3 [dark; base; light] shades of P.dir(k,:) - used for
%                   25/35/50 m water depth (Figs 8-9) and surface/5/10 m submergence (Fig 10)
%   P.design        4x3 colours for Gen-Sbs, Gen-Dbs, Off-Sbs, Off-Dbs (Fig 11)
P.blue       = [  0 114 178] / 255;
P.orange     = [230 159   0] / 255;
P.green      = [  0 158 115] / 255;
P.vermillion = [213  94   0] / 255;
P.dir = [P.blue; P.orange; P.green];
P.dirShades = cell(1, 3);
for k = 1:3
    c = P.dir(k, :);
    P.dirShades{k} = [c * 0.62; c; c + (1 - c) * 0.55];
end
P.design = [P.orange; P.green; P.blue; P.vermillion];
end
