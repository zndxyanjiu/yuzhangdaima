function cost = z_best()
search_number =100;
FJ=27;
[~,Ir,~] = Current1();
for i=1:search_number
    [uu,vv,order,A1,ii1]=start();
    [S1] = mst2(uu,vv,order,Ir);

    for k1=1:FJ
        S3((find(A1(2,:)==k1+1)))=S1(k1);      %按拓扑进行排序  
    end
    for j=1:FJ
        pop(i,j)=order(j);  %由MST解初始化
    end
        pop(i,FJ+1)=3500;  %中心位置初始化
        pop(i,FJ+2)=3000;
        pop(i,FJ+3:2*FJ+2)=S3;
        [S2,r,COST(i),Z,C,Sr,Ll,LP] = fobj(pop(i,1:FJ),pop(i,FJ+1),pop(i,FJ+2),pop(i,FJ+3:2*FJ+2),Ir,x,y);
end
cost = min(Fit)
end