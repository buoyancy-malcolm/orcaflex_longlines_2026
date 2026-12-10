function S = loadResults(name, design)
%LOADRESULTS  Read results/<name>_<design>.csv into a struct of row vectors.
%   S.test_ID holds the run IDs and S.backboneDepth the backbone depth in metres
%   (0 surface, -5, -10), as used by the filterFields conditions.
resultsDir = fullfile(fileparts(fileparts(fileparts(mfilename('fullpath')))), 'results');
T = readtable(fullfile(resultsDir, sprintf('%s_%s.csv', name, design)), 'TextType', 'char');
S = struct();
for v = T.Properties.VariableNames
    S.(v{1}) = T.(v{1}).';
end
S.test_ID = S.runId;
depth = zeros(size(S.submergence));
for k = 1:numel(depth)
    tok = regexp(S.submergence{k}, '^(\d+)mbsl$', 'tokens', 'once');
    if ~isempty(tok)
        depth(k) = -str2double(tok{1});
    end
end
S.backboneDepth = depth;
end
