function t_out = filterFields(t_in, conditionVector, sortOption)
if nargin < 3
    sortOption = 0;
end

% Build a single combined logical mask
mask = true(size(t_in.waterDepth));

for cc = 1:numel(conditionVector)
    mask = mask & eval("t_in." + conditionVector{cc});
end

% Apply mask only to fields that match the length
t_out = t_in;
fnames = fieldnames(t_in);

for ff = 1:numel(fnames)
    fname = fnames{ff};
    field = t_in.(fname);

    if isvector(field) && numel(field) == numel(mask)
        t_out.(fname) = field(mask);
    end
end

if sortOption == 1
    t_out = sortByCurrentsAndWave(t_out)
elseif sortOption == 2
    t_out = sortByDesignAndBackboneDepthAndWaveDirection(t_out)

end

    function S = sortByCurrentsAndWave(S)
        [~, idx] = sortrows([S.currentDirection(:), S.waveDirection(:)]);
        fields = fieldnames(S);
        for f = 1:numel(fields)
            val = S.(fields{f});
            if iscell(val) || isnumeric(val)
                S.(fields{f}) = val(idx);
            end
        end
    end

    function S = sortByDesignAndBackboneDepthAndWaveDirection(S)
        [~, idx] = sortrows([S.designCode(:), S.backboneDepth(:), S.waveDirection(:)]);
        fields = fieldnames(S);
        for f = 1:numel(fields)
            val = S.(fields{f});
            if iscell(val) || isnumeric(val)
                S.(fields{f}) = val(idx);
            end
        end
    end




end