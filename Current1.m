function [PZ,Ir,PZ1]=Current1()
FJ=27;
x(2:FJ+1)=xlsread('桂山数据.xlsx','A2:A28');
y(2:FJ+1)=xlsread('桂山数据.xlsx','B2:B28');
VCpCt=xlsread('桂山数据.xlsx','D2:F13');
GSFX=xlsread('桂山风向.xlsx','B2:B187'); % Total hours/days of Wind happening
the=xlsread('桂山风向.xlsx','A2:A187');  % Total angles of wind turbine associated.
Ur=35;%KV
Vo=11.3;%m/s
R1=178.3/2;
R2=178.3/2;%转子半径m DTU-10MW
h=8760;%hr
VV=zeros(1,FJ);
PZ=0;
Ir=zeros(1,FJ);
% Adjusting the wind direction
for i1=1:length(the)
    if the(i1)<=270
        the(i1)=270-the(i1);
    else
        the(i1)=630-the(i1);
    end
end

for i1=1:length(the)
    t=GSFX(i1);
    Pz=0;%每个角度总产能- Total capacity per angle
for i=2:FJ+1
    Vs=0;
    for j=2:FJ+1
        if i==j
            Vs=Vs+0;
        else 
%          [S,r1]=area(x(j),y(j),x(i),y(i),theta,R1,R2);
           [S,r1]=area(x(j),y(j),x(i),y(i),the(i1),R1,R2);
            V=Jensen(R1,R2,r1,S,Vo,VCpCt);
            Vs=Vs+(1-(V/Vo))^2;
        end
    end
    VV(i-1)=Vo*(1-sqrt(Vs));
    %Pr(i-1)=0.5*1.205*Cp*pi*(R2^2)*(VV(i-1)^3);%W
    Cp=VCpCt(find(VCpCt(:,1)==round(VV(i-1))),2);
    Pz=Pz+0.5*1.205*Cp*pi*(R2^2)*(VV(i-1)^3);  %- air density 1.205 at room temperature.
    Ir(i-1)=Ir(i-1)+(0.5*1.205*Cp*pi*(R2^2)*(VV(i-1)^3))/(sqrt(3)*Ur*1000)*t;%Ah
end
PZ=PZ+t*Pz;%Wh
%% 
end
PZ1=PZ/h;%W
for i=2:FJ+1
    Ir(i-1)=Ir(i-1)/h;
end
end