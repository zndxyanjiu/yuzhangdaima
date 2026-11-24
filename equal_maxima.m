function fit = equal_maxima(P,func_num)
func_num =2;
global bestfitness;
global bestindex;
global Pos;
global V;
global COST
FJ=27;
x = zeros(1,FJ+1);
y = zeros(1,FJ+1);
x(2:FJ+1)=xlsread('桂山数据.xlsx','I2:I28');
y(2:FJ+1)=xlsread('桂山数据.xlsx','J2:J28');
popsize = 100;
[~,Ir,~] = Current1();
for i =1:popsize
    [uu,vv,order,A1,ii1] = start();

    [S1] = mst2(uu,vv,order, Ir);
    for k1 = 1:FJ
        S3((find(A1(2,:)==k1+1)))=S1(k1);
    end

    for j = 1:FJ
        Pos(i,j) = order(j);
    end
    Pos(i,FJ+1) = 3500;
    Pos(i,FJ+2) = 3000;
    Pos(i,FJ+3:2*FJ+2) = S3;
    V(i,1:FJ) = 100*rand(1,FJ)-50;
    V(i,FJ+1:FJ+2) = 1000*rand(1,2)-500;
    V(i,FJ+3:2*FJ+2) = 2*rand(1,FJ)-1;
    [S2,r,COST(i),Z,C,Sr,Ll,LP] = fobj(Pos(i,1:FJ),Pos(i,FJ+1),Pos(i,FJ+2),Pos(i,FJ+3:2*FJ+2),Ir,x,y);
end
% COST =zeros(1, popsize);
% for i=1:popsize
% 
%end
[bestfitness bestindex] = min(COST)
fit = P.*min(COST)
end
