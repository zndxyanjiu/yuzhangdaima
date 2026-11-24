function [pbest,pbestCosts,costValues] = NBNC_PSO(func_num, x, pbest,v,pbestCosts,xmin, xmax, vmin, vmax)
global FEs;
global maxFEs;
maxFEs = get_maxfes(func_num);
lb = get_lb(func_num);
ub = get_ub(func_num);
[popsize,DIM] = size(x);
generation = 1;   % current generation
eval_cmaes = 0.2*maxFEs; % max evals for CMA-ES
maxGenPso = floor((maxFEs - eval_cmaes - FEs)/popsize); % max generations for NBNC-PSO
%% =========================== Phase1:pso evolution ==========================================================

% Search space parameters
w = 0.729;
c1 = 2.05*w;
c2 = 2.05*w;
str = ['The phase 1 of NBNC-PSO for Function','......']; 
disp(str);
while generation < maxGenPso
    if generation < maxGenPso
        [species,guide,num,meandis] = NBNC(pbestCosts,pbest, popsize,generation,maxGenPso);
        if generation == floor(0.25*maxGenPso)
            % Strategy of balancing the species
            [species,x,v,pbest,pbestCosts,guide] = balance_species(pbestCosts,pbest,x,v,func_num,species,num,meandis,guide);
        end
        costValues = cell(length(species),1);
        % v_tmp = w*v + c1*rand(popsize,DIM).*(pbest-x) + c2*rand(popsize,DIM).*(guide-x);
        % % Clamp the veloctiy 
        % oneForViolation = v_tmp < repmat(vmin,popsize,1);
        % v_tmp = (1-oneForViolation).*v_tmp + oneForViolation.*repmat(vmin,popsize,1); 
        % oneForViolation = v_tmp > repmat(vmax,popsize,1); 
        % v_tmp = (1-oneForViolation).*v_tmp + oneForViolation.*repmat(vmax,popsize,1);
        % % update current location
        % x_tmp = x + v_tmp;
        % % reflect
        % [x_tmp,v_tmp] = reflect(x_tmp,xmin,xmax,popsize,DIM,v_tmp);
        % x = x_tmp;
        % v = v_tmp;
        % % evaluate, Update pbest,pbestCosts
        % newCosts = equal_maxima(x_tmp, func_num);
        % FEs = FEs + popsize;
        % improved = newCosts > pbestCosts;
        % pbest(improved,:) = x(improved,:);
        % pbestCosts(improved,:) = newCosts(improved,:);
        generation = generation + 1;
    end 
end
for i = 1:length(species)
    costValues{i}= min(species(i).subcost);
   %disp(['Cost values for species ', num2str(i), ':']);
end
end
