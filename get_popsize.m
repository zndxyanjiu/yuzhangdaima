function [popsize] = get_popsize(func_num)
% initial the size of population
popsize_all = [1000,100,2000,2000,2000,2000,2000,2000,2000,2000,2000,2000,2000,2000,2000,2000];
popsize = popsize_all(func_num);
end