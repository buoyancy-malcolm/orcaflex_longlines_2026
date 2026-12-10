function t_out = convert2tonnes(t_in)
% Divide every tension field by 1000 (N -> tonnes-force).
% Works on a scalar struct of arrays and on an N-element struct array.
    t_out = t_in;
    names = fieldnames(t_out);
    fnames2convert = names(contains(names,'tension','IgnoreCase',true));
    for ff = 1:length(fnames2convert)
        fname0 = fnames2convert{ff};
        if isscalar(t_out)
            t_out.(fname0) = t_in.(fname0)./1000;
        else
            for kk = 1:numel(t_out)   % struct array: one element at a time
                t_out(kk).(fname0) = t_in(kk).(fname0)./1000;
            end
        end
    end
end
