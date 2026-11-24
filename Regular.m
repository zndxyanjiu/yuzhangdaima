FJ=27;
x = zeros(1,FJ+1);
y = zeros(1,FJ+1);
x(2:FJ+1) = xlsread('桂山数据.xlsx','I2:I28');
y(2:FJ+1) = xlsread('桂山数据.xlsx','J2:J28');
% x(1) = gbest(FJ+1);
% y(1) = gbest(FJ+2);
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