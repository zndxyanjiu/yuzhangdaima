global FEs;
global maxFEs;
global initial_flag;
initial_flag = 0;

clear all;
clc;
iteration=2000;
w = 0.729;
c1 = 2*w;
c2 = 2*w;
FJ=27;
% dir = xlsread('winddatawithangle.xlsx','A2:A7020');
% speed =xlsread('winddatawithangle.xlsx', 'B2:B7020');
% [figure_handle,count,speeds,directions,Table,Others] = WindRose(dir,speed,'AngleNorth',0,'nSpeeds',5,'AngleEast',90);

x = zeros(1,FJ+1);
y = zeros(1,FJ+1);
x(2:FJ+1) = xlsread('桂山数据.xlsx','A2:A28');
y(2:FJ+1) = xlsread('桂山数据.xlsx','B2:B28');
func_num = 2;
[~,Ir,~] = Current1();

dim = get_dimension(func_num); % get the dimension of function
maxFEs = get_maxfes(func_num);
lbounds = get_lb(func_num);
ubounds = get_ub(func_num); 
max_v = (ubounds-lbounds)/2 
min_v = -max_v
pop_size = get_popsize(func_num); % Set population size

% Initialize the swarm
global FEs;
pSelf = rand(pop_size, dim).*(ubounds - lbounds)+lbounds;
pFit = equal_maxima(pSelf,func_num);
pV= rand(pop_size, dim).*(max_v - min_v)+min_v;
pBest = pSelf;
pBestFit = pFit; 
FEs = 0;
FEs = FEs + pop_size;
%Evolve with NBNC_PSO
[pBest,pBestFit, costValues] = NBNC_PSO(func_num, pSelf, pBest,pV,pBestFit,lbounds, ubounds, min_v, max_v);
% The results analysis
FinalFit = cell2mat(costValues)
FinalFit = abs(FinalFit');  

% [Fitness1 first_ind] = min(FinalFit(:,:));
% [Fitness2 secnd_ind] = max(FinalFit(:,:));
% [Fitness3 third_ind] = min(FinalFit(FinalFit>Fitness1&FinalFit<Fitness2));
% for i = 1:pop_size
%     [uu,vv,order,A1,ii1] = start();
%     [S1] = mst2(uu,vv,order, Ir);
%     for k1 = 1:FJ
%         S3((find(A1(2,:)==k1+1)))=S1(k1);
%     end
%     for j = 1:FJ
%         Pos(i,j) = order(j); 
%     end
%     Pos(i,FJ+1) = 3500;
%     Pos(i,FJ+2) = 3000;
%     Pos(i,FJ+3:2*FJ+2) = S3;
%     V(i,1:FJ)=100*rand(1,FJ)-40;
%     V(i,FJ+1:FJ+2)=1000*rand(1,2)-600;
%     V(i,FJ+3:2*FJ+2)=2*rand(1,FJ)-0.5;
% end
global V;
global Pos;
global COST;
global bestindex;
% % for i = 1:length(FinalFit)
% %     Fitness(i) = FinalFit(i,1);
% %     Index(i) =(i);
% %     zbest1(i,:) = init_pos(Index(i),:);
% %     fitnesszbest(i) = Fitness(i)
% % end
init_pos =  Pos(:,:);
% init_pos1 = init_pos(:,:);
% init_pos2 = init_pos(:,:);
init_vel = V(:,:);
% init_vel1 = init_vel(:,:);
% init_vel2 = init_vel(:,:);

% zbest2 = init_pos(secnd_ind,:);
% zbest3 = init_pos(third_ind,:);
fitnessgbest = COST;
gbest = init_pos(bestindex,:);
pbest = init_pos;
popmax1=FJ+1;
popmin2=0;
popmax2=5000;
popmin3=1;
popmax3=6;
popmax=zeros(1,FJ);
Vmax1=50;
Vmin1=-Vmax1; 
Vmax2= 500;
Vmin2=-Vmax2; 
Vmax3= 1;
Vmin3=-Vmax3;
for i=1:FJ
    popmax(i)=(popmax1-i)*i;
end
popmin=1;
%fitnesszbest = FinalFit;
%fitnesszbest = Fitness1;
% fitnesszbest1 = Fitness2;
% fitnesszbest2 = Fitness3;
for kk = 1:length(FinalFit)
    fitnessgbest = COST;
    fitnesszbest(1,kk) = FinalFit(1,kk);
    fitnesszbest = fitnesszbest(1,kk);
    pbest = Pos;
    init_pos =Pos;
    init_vel =V;
    gbest = init_pos(bestindex,:);
for i = 1:iteration
    for j = 1:pop_size
        init_vel(j,:) = w*init_vel(j,:)+c1*rand*(pbest(j,:)-init_pos(j,:))+c2*rand*(gbest-init_pos(j,:));
        % init_vel1(j,:) = w*init_vel1(j,:)+c1*rand*(gbest(j,:)-init_pos1(j,:))+c2*rand*(zbest2-init_pos1(j,:));
        % init_vel2(j,:) = w*init_vel2(j,:)+c1*rand*(gbest(j,:)-init_pos2(j,:))+c2*rand*(zbest3-init_pos2(j,:));
        init_vel(j,find(init_vel(j,1:FJ)>Vmax1))=Vmax1;
        init_vel(j,find(init_vel(j,1:FJ)<Vmin1))=Vmin1;
        init_vel(j,find(init_vel(j,FJ+1:FJ+2)>Vmax2)+FJ)=Vmax2;
        init_vel(j,find(init_vel(j,FJ+1:FJ+2)<Vmin2)+FJ)=Vmin2;
        init_vel(j,find(init_vel(j,FJ+3:2*FJ+2)>Vmax3))=Vmax3;
        init_vel(j,find(init_vel(j,FJ+3:2*FJ+2)<Vmin3))=Vmin3;
        for m = 1:FJ
            init_pos(j,m) = round(init_pos(j,m)+init_vel(j,m));
            % init_pos1(j,m)= round(init_pos1(j,m)+init_vel1(j,m));
            % init_pos2(j,m) = round(init_pos2(j,m)+init_vel2(j,m));
        end
        for m = FJ+1:FJ+2
            init_pos(j,m) = init_pos(j,m)+init_vel(j,m);
            % init_pos1(j,m) = init_pos1(j,m)+init_vel1(j,m);
            % init_pos2(j,m) = init_pos2(j,m)+init_vel2(j,m);
        end
        for m = FJ+3:2*FJ+2
            init_pos(j,m) = round(init_pos(j,m)+init_vel(j,m));
            % init_pos1(j,m) = round(init_pos1(j,m)+init_vel1(j,m));
            % init_pos2(j,m) = round(init_pos2(j,m)+init_vel2(j,m));
        end
        for k=1:FJ
            if init_pos(j,k)>popmax(k)
                init_pos(j,k) = popmax(k);
            elseif init_pos(j,k)<popmin
                init_pos(j,k)=popmin;
            end
        end
        for k = FJ+1:FJ+2
            if init_pos(j,k)>popmax2
                init_pos(j,k) =popmax2;
            elseif init_pos(j,k)<popmin2
                init_pos(j,k) = popmin2;
            end
        end
        for k = FJ+3:2*FJ+2
            if init_pos(j,k)>popmax3
                init_pos(j,k)=popmax3;
            elseif init_pos(j,k)<popmin3
                init_pos(j,k)=popmin3;
            end
        end
        init_pos(i,FJ+1)= 3500;
        % init_pos1(i,FJ+1) = 3500;
        % init_pos2(i,FJ+1) =3500;
        init_pos(i,FJ+2) =3000;
        % init_pos1(i,FJ+2)=3000;
        % init_pos2(i,FJ+2)=3000;
        [~,~,fitness(j),~,~,~,~,~] = fobj(init_pos(j,1:FJ),init_pos(j,FJ+1),init_pos(j,FJ+2),init_pos(j,FJ+3:2*FJ+2),Ir,x,y);
        % [~,~,fitness1(j),~,~,~,~,~] = fobj(init_pos1(j,1:FJ),init_pos1(j,FJ+1),init_pos1(j,FJ+2),init_pos1(j,FJ+3:2*FJ+2),Ir,x,y);
        % [~,~,fitness2(j),~,~,~,~,~] = fobj(init_pos2(j,1:FJ),init_pos2(j,FJ+1),init_pos2(j,FJ+2),init_pos2(j,FJ+3:2*FJ+2),Ir,x,y);
    end
 
    for j = 1:pop_size
         if fitness(j)<fitnessgbest(j) 
             pbest(j,:)=init_pos(j,:);
             fitnessgbest(j)=fitness(j);
         end
         if fitness(j)<fitnesszbest
             gbest = init_pos(j,:);
             fitnesszbest = fitness(j);
         end 
    end
    xx(i) = fitnesszbest;
    % yy(i) = fitnesszbest1;
    % zz(i) = fitnesszbest2;
    iterate(kk,i) = xx(i);
          
    if mod(i,100)==0
        display(['At iteration ', num2str(i),' the solution for 1st case ', num2str(fitnesszbest)])%, ' for 2nd case', num2str(fitnesszbest1),' for 3rd case', num2str(fitnesszbest2)]); 
    end
end

figure(kk)
% plot(xx,'LineWidth', 1 , 'color', 'r')

% N =[1,2,3];
% for ii = 1:length(N)
    % if ii ==1
[Cable_Type,Cable_Conction, Cost,Z, C, Srb, LIb, LPb ] = fobj(gbest(1:FJ),gbest(FJ+1),gbest(FJ+2),gbest(FJ+3:2*FJ+2),Ir,x,y);
    % elseif ii==2
        % [Cable_Type,Cable_Conction, Cost,Z, C, Srb, LIb, LPb ] = fobj(zbest2(1:FJ),zbest2(FJ+1),zbest2(FJ+2),zbest2(FJ+3:2*FJ+2),Ir,x,y);
    % else
        % [Cable_Type,Cable_Conction, Cost,Z, C, Srb, LIb, LPb ] = fobj(zbest3(1:FJ),zbest3(FJ+1),zbest3(FJ+2),zbest3(FJ+3:2*FJ+2),Ir,x,y);
    % end
% figure (ii)
% Cable_Type = S2(N(1,ii));
% Cable_Conction = rb(N(1,ii));
for i=1:length(Srb)-1
Srb(i)=Srb(i+1);
end
Srb(28)=[];
C_1(kk) = C;
Z_1(kk) =Z;
Cost_1(kk) = Cost;
LIb_1(kk) = LIb;
LPb_1(kk) = LPb;
% x(1)= 3414;
% y(1) =2639;
x(1) = gbest(FJ+1);
y(1) = gbest(FJ+2);
scatter(x(2:FJ+1),y(2:FJ+1),12,'k');
hold on;
scatter(x(1),y(1),'r','filled');
 for  j=1:length(x)
    text(x(j),y(j),num2str(j));
 end
 % title("Multimodal graph with \alpha parameter")
 xlabel('x(m)')
 ylabel('y(m)')
 K=zeros(FJ+1,FJ+1);
for i=1:length(Cable_Conction(1,:))
    K(Cable_Conction(1,i),Cable_Conction(2,i))=1;
end
Graph_1=zeros(FJ+1,FJ+1);
a1=find(Cable_Type==1);
index1=[];
for i=1:length(a1)
    index1=[index1,(find(Cable_Conction(2,:)==a1(i)+1))];
end
if ~isempty(index1)
    for i=1:length(index1)
        Graph_1(Cable_Conction(1,index1(i)),Cable_Conction(2,index1(i)))=1;
    end
end
gplot(Graph_1,[x',y'],'b');
Graph_2=zeros(FJ+1,FJ+1);
Model_2Index=find(Cable_Type==2);
Index2=[];
for i=1:length(Model_2Index)
Index2=[Index2,(find(Cable_Conction(2,:)==Model_2Index(i)+1))];
end
if ~isempty(Index2)
for i=1:length(Index2)
Graph_2(Cable_Conction(1,Index2(i)),Cable_Conction(2,Index2(i)))=1;
end
end
gplot(Graph_2,[x',y'],'g');
Graph_3=zeros(FJ+1,FJ+1);
Model_3Index=find(Cable_Type==3);
Index3=[];
for i=1:length(Model_3Index)
Index3=[Index3,(find(Cable_Conction(2,:)==Model_3Index(i)+1))];
end
if ~isempty(Index3)
for i=1:length(Index3)
Graph_3(Cable_Conction(1,Index3(i)),Cable_Conction(2,Index3(i)))=1;
end
end
gplot(Graph_3,[x',y'],'m');
Graph_4=zeros(FJ+1,FJ+1);
Model_4Index=find(Cable_Type==4);
Index4=[];
for i=1:length(Model_4Index)
Index4=[Index4,(find(Cable_Conction(2,:)==Model_4Index(i)+1))];
end
if ~isempty(Index4)
for i=1:length(Index4)
Graph_4(Cable_Conction(1,Index4(i)),Cable_Conction(2,Index4(i)))=1;
end
end
gplot(Graph_4,[x',y'],'k');
Graph_5=zeros(FJ+1,FJ+1);
Model_5Index=find(Cable_Type==5);
Index5=[];
for i=1:length(Model_5Index)
Index5=[Index5,(find(Cable_Conction(2,:)==Model_5Index(i)+1))];
end
if ~isempty(Index5)
for i=1:length(Index5)
Graph_5(Cable_Conction(1,Index5(i)),Cable_Conction(2,Index5(i)))=1;
end
end
gplot(Graph_5,[x',y'],'r');
Graph_6 =zeros(FJ+1, FJ+1);
Model_6Index=find(Cable_Type ==6);
Index6=[];
for i=1:length(Model_6Index)
    Index6=[Index6,(find(Cable_Conction(2,:)==Model_6Index(i)+1))];
end
if ~isempty(Index6)
    for i=1:length(Index6)
        Graph_6(Cable_Conction(1,Index6(i)),Cable_Conction(2,Index6(i)))=1;
    end
end
% scatter(x(2:FJ+1),y(2:FJ+1),'r','o');
% scatter(x(1),y(1),'g','filled');
 for  ii=1:length(x)
 text(x(ii),y(ii),num2str(ii));
 end
T1=zeros(FJ+1,FJ+1);
a1=find(Srb==1);
b1=[];
for i=1:length(a1)
b1=[b1,(find(Cable_Conction(2,:)==a1(i)+1))];
end
if ~isempty(b1)
for i=1:length(b1)
T1(Cable_Conction(1,b1(i)),Cable_Conction(2,b1(i)))=1;
end
end
gplot(T1,[x',y'],'b');
T2=zeros(FJ+1,FJ+1);
a2=find(Srb==2);
b2=[];
for i=1:length(a2)
b2=[b2,(find(Cable_Conction(2,:)==a2(i)+1))];
end
if ~isempty(b2)
for i=1:length(b2)
T2(Cable_Conction(1,b2(i)),Cable_Conction(2,b2(i)))=1;
end
end
gplot(T2,[x',y'],'g');
T3=zeros(FJ+1,FJ+1);
a3=find(Srb==3);
b3=[];
for i=1:length(a3)
b3=[b3,(find(Cable_Conction(2,:)==a3(i)+1))];
end
if ~isempty(b3)
for i=1:length(b3)
T3(Cable_Conction(1,b3(i)),Cable_Conction(2,b3(i)))=1;
end
end
gplot(T3,[x',y'],'m');
T4=zeros(FJ+1,FJ+1);
a4=find(Srb==4);
b4=[];
for i=1:length(a4)
b4=[b4,(find(Cable_Conction(2,:)==a4(i)+1))];
end
if ~isempty(b4)
for i=1:length(b4)
T4(Cable_Conction(1,b4(i)),Cable_Conction(2,b4(i)))=1;
end
end
gplot(T4,[x',y'],'k');
T5=zeros(FJ+1,FJ+1);
a5=find(Srb==5);
b5=[];
for i=1:length(a5)
b5=[b5,(find(Cable_Conction(2,:)==a5(i)+1))];
end
if ~isempty(b5)
for i=1:length(b5)
T5(Cable_Conction(1,b5(i)),Cable_Conction(2,b5(i)))=1;
end
end
gplot(T5,[x',y'],'r');
T6=zeros(FJ+1,FJ+1);
a6=find(Srb==6);
b6=[];
for i=1:length(a6)
b6=[b6,(find(Cable_Conction(2,:)==a6(i)+1))];
end
if ~isempty(b6)
for i=1:length(b6)
T6(Cable_Conction(1,b6(i)),Cable_Conction(2,b6(i)))=1;
end
end
gplot(T6,[x',y'],'y');
legend()
clear fitness
clear fitnessgbest
clear fitnesszbest
clear pbest
clear gbest

 end
